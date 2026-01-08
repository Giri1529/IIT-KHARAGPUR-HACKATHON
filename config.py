from dataclasses import dataclass, field
from typing import List

@dataclass
class Config:
    # Data Settings
    chunk_size: int = 2000
    chunk_overlap: int = 500
    
    # Models
    anthropic_model: str = "claude-3-haiku-20240307"  # Claude 3 Haiku (fast, widely available)
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    
    # Agents
    # Weights for [Timeline, Character, Causal, World]
    agent_weights: List[float] = field(default_factory=lambda: [0.25, 0.25, 0.25, 0.25])
    
    # Classification
    classification_threshold: float = 0.5
    
    # System
    max_retries: int = 3
    retry_delay: int = 2
    cache_enabled: bool = True
