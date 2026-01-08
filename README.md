# KDSH 2026: Long-Form Narrative Consistency Classification - Track A
**Team**: [TEAM NAME]

## Architecture Overview
```mermaid
graph LR
    A[Narrative & Backstory] --> B(Smart Chunking)
    B --> C(Constraint Extraction API)
    C --> D{Multi-Agent Validator}
    D -->|Timeline Agent| E[Timeline Score]
    D -->|Character Agent| F[Character Score]
    D -->|Causal Agent| G[Causal Score]
    D -->|World Agent| H[World Score]
    E & F & G & H --> I[Weighted Aggregation]
    I --> J[Final Class & Rationale]
```

## Quick Start

### 1. Setup
```bash
python -m venv venv
# Windows
.\venv\Scripts\activate
# Linux/Mac
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Configure Credentials
Copy `.env.example` to `.env` and add your API keys:
```
ANTHROPIC_API_KEY=...
OPENAI_API_KEY=...
```

### 3. Prepare Data
Run the setup script to organize the CSVs:
```bash
python setup_data.py
```

### 4. Run Pipeline
**Test Single Story:**
```bash
python test_single.py
```

**Full Inference:**
```bash
python main.py --data_dir dataset/test --output_file results.csv
```

**Training Mode (Validation):**
```bash
python main.py --data_dir dataset/train --mode train
```

## Features
- **Chapter-Aware Chunking**: Intelligently splits novels by chapters or paragraphs.
- **Structured Extraction**: Uses Claude to extract JSON constraints (Events, Rules, Traits).
- **Multi-Agent RAG**: 4 specialized agents verify consistency against extracted facts.
- **Caching**: Stores expensive API results to disk.
- **Resilience**: Graceful error handling and progress tracking.

## Troubleshooting
- **API Rate Limits**: Increase `retry_delay` in `config.py`.
- **Memory/Disk**: Reduce `cache_enabled` or delete `cache/` folder if too large.
