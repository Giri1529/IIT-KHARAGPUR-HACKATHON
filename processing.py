import re
import json
import os
import time
import logging
from typing import List, Dict, Any
import anthropic
from dotenv import load_dotenv
from config import Config

load_dotenv()

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class Processor:
    def __init__(self, config: Config):
        self.config = config
        self.client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    def chunk_narrative_smart(self, text: str) -> List[Dict[str, Any]]:
        """
        Chunks narrative text based on chapters if possible, otherwise by length.
        Returns list of chunks with metadata.
        """
        chunks = []
        
        # Try finding typical chapter headings
        # Patterns: "Chapter 1", "CHAPTER I", "1.", etc.
        chapter_pattern = re.compile(r'(?:^|\n)\s*(?:CHAPTER|Chapter)\s+(?:[IVXLCDM]+|\d+)', re.IGNORECASE)
        
        matches = list(chapter_pattern.finditer(text))
        
        if len(matches) > 1:
            logger.info(f"Found {len(matches)} chapters. Using chapter-based chunking.")
            for i in range(len(matches)):
                start_idx = matches[i].start()
                end_idx = matches[i+1].start() if i + 1 < len(matches) else len(text)
                
                chunk_text = text[start_idx:end_idx]
                
                # If chapter is too large, split it further
                if len(chunk_text) > self.config.chunk_size * 2: # heuristic buffer
                    sub_chunks = self._split_text_by_size(chunk_text)
                    for j, sub in enumerate(sub_chunks):
                        chunks.append({
                            "text": sub,
                            "index": len(chunks),
                            "source": f"Chapter {i+1} Part {j+1}"
                        })
                else:
                    chunks.append({
                        "text": chunk_text,
                        "index": len(chunks),
                        "source": f"Chapter {i+1}"
                    })
        else:
            logger.info("No distinct chapters found. Using standard overlap chunking.")
            text_chunks = self._split_text_by_size(text)
            for i, chunk_text in enumerate(text_chunks):
                chunks.append({
                    "text": chunk_text,
                    "index": i,
                    "source": f"Chunk {i+1}"
                })
                
        return chunks

    def _split_text_by_size(self, text: str) -> List[str]:
        chunks = []
        start = 0
        while start < len(text):
            end = start + self.config.chunk_size
            if end < len(text):
                # Try to break at a paragraph or sentence
                # Look for last newline in the window
                last_newline = text.rfind('\n', start, end)
                last_period = text.rfind('. ', start, end)
                
                if last_newline != -1 and last_newline > start + self.config.chunk_size // 2:
                    end = last_newline + 1
                elif last_period != -1 and last_period > start + self.config.chunk_size // 2:
                    end = last_period + 1
            
            chunks.append(text[start:end])
            start = end - self.config.chunk_overlap
            if start >= len(text): # Avoid infinite loop if overlap >= chunk size (forbidden by logic usually)
                 break
        return chunks

    def extract_constraints_from_chunk(self, chunk: Dict[str, Any], story_id: str, cache_dir: str) -> Dict[str, Any]:
        """
        Extracts structured constraints from a narrative chunk using Claude.
        """
        chunk_id = f"{story_id}_chunk_{chunk['index']}"
        cache_path = os.path.join(cache_dir, f"{chunk_id}.json")
        
        if self.config.cache_enabled and os.path.exists(cache_path):
            with open(cache_path, 'r', encoding='utf-8') as f:
                return json.load(f)

        prompt = f"""
You are an expert literary analyst. Your task is to extract structured narrative constraints from the following text chunk.
Focus on factual details that establish consistency rules for the story world and characters.

Extract the following categories into a JSON object:
1. "characters": List of character objects with "name" and "attributes" (traits, history, physical description).
2. "events": List of significant plot events with "description" and relative "order" (e.g., "past", "childhood", "current").
3. "causal_links": distinct cause-and-effect relationships found in the text.
4. "world_rules": factual statements about how the world works (physics, magic, society, technology).

Example Input:
"Sarah feared water since her brother drowned when she was seven."
Example Output:
{{
  "characters": [{{"name": "Sarah", "attributes": ["aquaphobia", "had brother", "experienced trauma at age seven"]}}],
  "events": [{{"description": "brother drowned", "order": "childhood"}}],
  "causal_links": [{{"cause": "brother's drowning", "effect": "Sarah's fear", "type": "enables"}}],
  "world_rules": ["trauma causes lasting psychological effects"]
}}

Text Chunk (truncated):
{chunk['text'][:3000]}

Return ONLY valid JSON. No markdown formatting.
"""
        
        for attempt in range(self.config.max_retries):
            try:
                message = self.client.messages.create(
                    model=self.config.anthropic_model,
                    max_tokens=1024,
                    temperature=0,
                    system="You are a precise data extraction assistant that outputs only valid JSON.",
                    messages=[
                        {"role": "user", "content": prompt}
                    ]
                )
                
                content = message.content[0].text
                # Clean potential markdown
                content = content.replace("```json", "").replace("```", "").strip()
                
                data = json.loads(content)
                
                # Save to cache
                if self.config.cache_enabled:
                    os.makedirs(cache_dir, exist_ok=True)
                    with open(cache_path, 'w', encoding='utf-8') as f:
                        json.dump(data, f, indent=2)
                        
                return data
                
            except Exception as e:
                logger.error(f"Error processing chunk {chunk_id}: {e}")
                if attempt < self.config.max_retries - 1:
                    time.sleep(self.config.retry_delay * (2 ** attempt))
                else:
                    return {"characters": [], "events": [], "causal_links": [], "world_rules": []}

        return {"characters": [], "events": [], "causal_links": [], "world_rules": []}
