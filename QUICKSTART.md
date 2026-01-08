# KDSH 2026 - Quick Start Guide

## ✅ Current Status
Your validation is **currently running** (processing 10 training stories). This will take several minutes.

---

## 🚀 How to Run the Program

### Option 1: Test Single Story (Quick Verification)
**Purpose**: Verify the pipeline works on 1 story (~2-3 minutes)
```bash
python test_single.py
```
**Output**: Console output showing chunking → extraction → agents → final classification

---

### Option 2: Small Validation Batch (Check Accuracy)
**Purpose**: Process 5-10 stories and get accuracy metrics
```bash
python main.py --data_dir dataset/train --mode train --limit 10
```
**Output**: 
- `output/train_results.csv` - predictions for each story
- `output/metrics.json` - accuracy score
- Console prints: `Validation Accuracy: X.XX`

---

### Option 3: Full Test Set Inference (Competition Submission)
**Purpose**: Generate predictions for the entire test set
```bash
python main.py --data_dir dataset/test --output_file results.csv
```
**Output**: `results.csv` with columns `story_id,prediction,rationale`

---

## 📊 Checking Results

### View Predictions
```bash
# On Windows (PowerShell)
Get-Content output/train_results.csv

# Or open in Excel/Notepad
```

### View Accuracy Metrics
```bash
Get-Content output/metrics.json
```

---

## ⚙️ Configuration

### Change Model (if API issues)
Edit `config.py` line 11:
```python
anthropic_model: str = "claude-3-haiku-20240307"  # Current working model
```

### Adjust Processing Speed
Edit `config.py`:
```python
chunk_size: int = 1000  # Smaller = faster but less context
```

Or limit chunks processed in `main.py` line 82:
```python
chunks_to_process = chunks[:5]  # Process only first 5 chunks
```

---

## 🎯 Current Running Command
You have a validation running right now:
```
python main.py --data_dir dataset/train --mode train --limit 10
```

**Wait for it to finish** (look for "Validation Accuracy: X.XX" in console), then check:
- `output/train_results.csv`
- `output/metrics.json`
