import os
import shutil
from data_loader import DataLoader
from processing import Processor
from agents import MultiAgentVerifier
from config import Config
import logging

# Configure logging to console
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')

def test_single():
    print("=== TEST SINGLE STORY VERIFICATION ===")
    
    # 1. Setup specific test case
    # Taking first available story from train set
    data_dir = "dataset/train"
    if not os.path.exists(data_dir):
        print("Dataset not found. Please run setup_data.py first.")
        return

    stories = [d for d in os.listdir(data_dir) if d.startswith("story_")]
    if not stories:
        print("No stories found in dataset/train.")
        return
        
    target_story_id = stories[0].replace("story_", "")
    print(f"Testing on Story ID: {target_story_id}")

    config = Config()
    config.cache_enabled = False # Force fresh run for test
    
    loader = DataLoader(data_dir)
    story_data = loader.load_story(target_story_id)
    
    print(f"Loaded Narrative: {len(story_data.narrative_text)} chars")
    print(f"Loaded Backstory: {story_data.backstory_text}")
    print(f"Ground Truth Label: {story_data.label}")

    # 2. Chunking
    print("\n--- Running Chunking ---")
    processor = Processor(config)
    chunks = processor.chunk_narrative_smart(story_data.narrative_text)
    print(f"Generated {len(chunks)} chunks.")
    print(f"Sample Chunk 1 Source: {chunks[0]['source']}")
    
    # 3. Extraction (Process only 3 chunks for test speed)
    print("\n--- Running Constraint Extraction (First 3 chunks) ---")
    all_constraints = {"characters": [], "events": [], "causal_links": [], "world_rules": []}
    
    for i in range(min(3, len(chunks))):
        print(f"Extracting from chunks[{i}]...")
        constraints = processor.extract_constraints_from_chunk(chunks[i], target_story_id, "cache_test")
        print(f"  Found {len(constraints['characters'])} chars, {len(constraints['events'])} events.")
        
        for k in all_constraints:
            all_constraints[k].extend(constraints.get(k, []))

    # 4. Agents
    print("\n--- Running Agents ---")
    verifier = MultiAgentVerifier(config)
    
    print("Calling Classifier...")
    result = verifier.classify(story_data.backstory_text, all_constraints)
    
    print("\n=== FINAL RESULT ===")
    print(f"Prediction: {result['prediction']} (1=Consistent, 0=Inconsistent)")
    print(f"Score: {result['score']:.4f}")
    print(f"Rationale: {result['rationale']}")
    
    if story_data.label is not None:
        print(f"Match with Ground Truth: {'YES' if result['prediction'] == story_data.label else 'NO'}")

if __name__ == "__main__":
    test_single()
