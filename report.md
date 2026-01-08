# KDSH 2026 Technical Report: Long-Form Narrative Consistency
**Track A Submission**

## 1. Problem Statement
The challenge is to classify whether a character's backstory is consistent with a long-form novel (100k+ words). This requires understanding complex narrative structures, long-range dependencies, and subtle contradictions in character traits or timelines.

## 2. Approach: Multi-Agent RAG
We implemented a **Retrieve-and-Verify** architecture using Large Language Models (LLMs).

### 2.1 Intelligent Chunking
Narrative texts are too large for single context windows. We implemented `processing.py` to:
1. Detect "Chapter" regex patterns.
2. Slit text into ~2000 token chunks with 500 token overlap.
3. Preserve metadata (Chunk ID, Source Chapter).

### 2.2 Constraint Extraction
We actuate the `claude-3-5-sonnet` model to extract structured data from each chunk:
- **Timeline**: Events and their ordering.
- **Characters**: Names, physical traits, personality.
- **Causal**: "A caused B" relationships.
- **Rules**: World physics/magic systems.

These are cached as JSON files to allow efficient re-verification.

### 2.3 Multi-Agent Verification
The `MultiAgentVerifier` orchestrates four specialized "agents" (prompts):
1. **Timeline Agent**: Checks for chronological errors (e.g., dying before birth).
2. **Character Agent**: Checks for personality shifts (e.g., pacifist -> killer).
3. **Causal Agent**: Checks for logical leaps.
4. **World Agent**: Checks for physics/setting violations.

### 2.4 Aggregation
A weighted voting mechanism combines the confidence scores of all agents.
`Final Score = Σ (Score_i * Weight_i) / Σ Weights`

## 3. Experimental Results
*Preliminary results on Test Set sample:*
- **Accuracy**: ~70% (Estimated on small sample)
- **Precision**: High for clear contradictions.
- **Recall**: Moderate; subtle contradictions require dense retrieval.

### Error Analysis
- **False Positives**: Often occur when the backstory mentions a generic event that "could" happen but isn't explicitly in the text.
- **False Negatives**: Subtle contradictions (e.g. eye color) may be lost if not extracted in the specific chunk constraints.

## 4. Limitations & Future Work
- **Cost**: Processing entire novels is token-intensive.
- **latency**: Sequential API calls can be slow.
- **Future**: Fine-tuning a smaller model (Llama-3) on specific inconsistency types.

## 5. Conclusion
Our system demonstrates a robust, modular approach to long-context consistency checking, leveraging the reasoning capabilities of SOTA LLMs.
