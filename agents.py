import json
import os
import logging
import anthropic
from typing import List, Dict, Any
from config import Config
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class AgentResult:
    consistent: float # 0.0 to 1.0 (though usually binary 0 or 1, float allows for "unsure" 0.5 if desired)
    confidence: float
    violations: List[str]
    supporting_evidence: List[str]
    rationale: str

class MultiAgentVerifier:
    def __init__(self, config: Config):
        self.config = config
        self.client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    def _call_agent(self, system_prompt: str, user_prompt: str) -> Dict[str, Any]:
        for attempt in range(self.config.max_retries):
            try:
                message = self.client.messages.create(
                    model=self.config.anthropic_model,
                    max_tokens=1024,
                    temperature=0.0,
                    system=system_prompt,
                    messages=[{"role": "user", "content": user_prompt}]
                )
                content = message.content[0].text
                content = content.replace("```json", "").replace("```", "").strip()
                return json.loads(content)
            except Exception as e:
                logger.error(f"Agent error: {e}")
                if attempt == self.config.max_retries - 1:
                    # Return safe default failure
                    return {
                        "consistent": False,
                        "confidence": 0.0,
                        "violations": ["Agent failed to process"],
                        "supporting_evidence": [],
                        "rationale": "API Error"
                    }
        return {} # Should be unreachable

    def agent_timeline_check(self, backstory: str, all_constraints: Dict[str, Any]) -> AgentResult:
        events = [e['description'] for e in all_constraints.get('events', [])]
        context = "\n- ".join(events[:50]) # Limit context window usage
        
        system = "You are a timeline consistency expert. Return JSON with 'consistent' (bool), 'confidence' (0.0-1.0), 'violations' (list), 'supporting_evidence' (list), 'rationale' (string)."
        prompt = f"""
        Analyze if the following Character Backstory contradicts the established Narrative Timeline.
        
        Narrative Timeline Events (Sample):
        - {context}
        
        Character Backstory:
        {backstory}
        
        Check for:
        1. Anachronisms (doing things before they happened).
        2. Age consistency (being adult when supposed to be child).
        3. Impossible presence (being in two places at once).
        """
        
        res = self._call_agent(system, prompt)
        return AgentResult(
            consistent=1.0 if res.get('consistent') else 0.0,
            confidence=res.get('confidence', 0.5),
            violations=res.get('violations', []),
            supporting_evidence=res.get('supporting_evidence', []),
            rationale=res.get('rationale', "")
        )

    def agent_character_check(self, backstory: str, all_constraints: Dict[str, Any]) -> AgentResult:
        chars = all_constraints.get('characters', [])
        #Flatten attributes
        context_lines = []
        for c in chars:
            attrs = ", ".join(c.get('attributes', []))
            context_lines.append(f"{c.get('name')}: {attrs}")
        context = "\n".join(context_lines[:50])

        system = "You are a character consistency expert. Return JSON with keys: consistent, confidence, violations, supporting_evidence, rationale."
        prompt = f"""
        Analyze if the Character Backstory contradicts known character traits or relationships.
        
        Known Character Traits:
        {context}
        
        Character Backstory:
        {backstory}
        
        Check for:
        1. Personality contradictions (pacifist suddenly violent).
        2. Relationship errors (hating a friend).
        3. Conflicting background details.
        """
        res = self._call_agent(system, prompt)
        return AgentResult(
            consistent=1.0 if res.get('consistent') else 0.0,
            confidence=res.get('confidence', 0.5),
            violations=res.get('violations', []),
            supporting_evidence=res.get('supporting_evidence', []),
            rationale=res.get('rationale', "")
        )

    def agent_causal_check(self, backstory: str, all_constraints: Dict[str, Any]) -> AgentResult:
        links = all_constraints.get('causal_links', [])
        context_lines = [f"{l.get('cause')} -> {l.get('effect')}" for l in links]
        context = "\n".join(context_lines[:50])
        
        system = "You are a causal reasoning expert. Return JSON with keys: consistent, confidence, violations, supporting_evidence, rationale."
        prompt = f"""
        Analyze if the Character Backstory is causally possible given the narrative logic.
        
        Narrative Causal Chains:
        {context}
        
        Character Backstory:
        {backstory}
        
        Check for:
        1. Breaks in cause-effect logic.
        2. Events that enable things that shouldn't be possible.
        """
        res = self._call_agent(system, prompt)
        return AgentResult(
            consistent=1.0 if res.get('consistent') else 0.0,
            confidence=res.get('confidence', 0.5),
            violations=res.get('violations', []),
            supporting_evidence=res.get('supporting_evidence', []),
            rationale=res.get('rationale', "")
        )

    def agent_world_rules_check(self, backstory: str, all_constraints: Dict[str, Any]) -> AgentResult:
        rules = all_constraints.get('world_rules', [])
        context = "\n- ".join(rules[:50])
        
        system = "You are a world-building consistency expert. Return JSON with keys: consistent, confidence, violations, supporting_evidence, rationale."
        prompt = f"""
        Analyze if the Character Backstory violates the rules of the world (physics, magic, tech, social norms).
        
        World Rules:
        {context}
        
        Character Backstory:
        {backstory}
        """
        res = self._call_agent(system, prompt)
        return AgentResult(
            consistent=1.0 if res.get('consistent') else 0.0,
            confidence=res.get('confidence', 0.5),
            violations=res.get('violations', []),
            supporting_evidence=res.get('supporting_evidence', []),
            rationale=res.get('rationale', "")
        )

    def classify(self, backstory: str, all_constraints: Dict[str, Any]) -> Dict[str, Any]:
        results = [
            self.agent_timeline_check(backstory, all_constraints),
            self.agent_character_check(backstory, all_constraints),
            self.agent_causal_check(backstory, all_constraints),
            self.agent_world_rules_check(backstory, all_constraints)
        ]
        
        weighted_score = 0.0
        total_confidence = 0.0
        
        rationale_parts = []
        
        for res, weight in zip(results, self.config.agent_weights):
            weighted_score += res.consistent * res.confidence * weight
            total_confidence += res.confidence * weight
            
            if res.consistent < 0.5 and res.violations:
                rationale_parts.append(f"Violation: {res.violations[0]}")
            elif res.consistent > 0.5 and res.supporting_evidence:
                rationale_parts.append(f"Evidence: {res.supporting_evidence[0]}")
        
        final_score = weighted_score / total_confidence if total_confidence > 0 else 0
        prediction = 1 if final_score > self.config.classification_threshold else 0
        
        # Construct final rationale
        full_rationale = "; ".join(rationale_parts) if rationale_parts else "No strong evidence found."
        
        return {
            "prediction": prediction,
            "rationale": full_rationale,
            "score": final_score
        }
