# GitHub Push Instructions

## Step-by-Step Process

### 1. Initialize Git Repository
```bash
cd "d:\Desktop\Giridhar\IIT Hackathon"
git init
```

### 2. Configure Git (If first time)
```bash
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"
```

### 3. Add Remote Repository
```bash
git remote add origin https://github.com/Giri1529/IIT-KHARAGPUR-HACKATHON.git
```

### 4. Check What Will Be Committed
```bash
git status
```
**Expected**: You should see source code files (.py, .md, .sh, Dockerfile, etc.) in green.  
**Should NOT see**: .env, cache/, logs/, output/, __pycache__/

### 5. Add All Files (Respecting .gitignore)
```bash
git add .
```

### 6. Create First Commit
```bash
git commit -m "Initial commit: KDSH 2026 Track A submission - Multi-Agent RAG for Narrative Consistency"
```

### 7. Push to GitHub
```bash
git branch -M main
git push -u origin main
```

### 8. Verify on GitHub
Visit: https://github.com/Giri1529/IIT-KHARAGPUR-HACKATHON

---

## ⚠️ Security Check Before Pushing

**CRITICAL**: Make sure your `.env` file is NOT being committed:
```bash
git status | findstr ".env"
```
If `.env` appears, **STOP** and verify `.gitignore` is working.

---

## 📦 What Gets Pushed

✅ **Included** (Source Code):
- main.py, processing.py, agents.py, data_loader.py, config.py
- README.md, report.md, QUICKSTART.md
- Dockerfile, run_submission.sh
- requirements.txt
- .env.example (template only, no actual keys)

❌ **Excluded** (Local/Sensitive):
- .env (contains your API keys!)
- cache/, logs/, output/
- __pycache__/
- dataset/ (too large for GitHub)
- validation_results.csv

---

## 🔄 Future Updates

After making changes:
```bash
git add .
git commit -m "Description of changes"
git push
```
