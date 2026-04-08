# Setup Guide - SRE RCA Agent

Complete setup in 4 steps using your Pluralsight AWS sandbox (4-hour duration).

## Timeline: ~2.5 hours to full deployment

```
Hour 1: GitHub Setup (30 min) + AWS Setup (30 min)
Hour 1.5: Code & Testing (30 min)
Hour 2: Live Demo & Documentation (30 min)
```

---

## Step 1: GitHub Setup (30 minutes)

### 1.1 Create Repository

```bash
# Create new repo on GitHub at github.com/new
# Name: sre-agent-rca
# Description: AI-powered SRE incident response agent
# Public (for portfolio)

# Clone locally
git clone https://github.com/YOUR_USER/sre-agent-rca
cd sre-agent-rca

# Copy all files from this directory
cp -r * .
git add .
git commit -m "Initial: SRE RCA Agent setup"
git push -u origin main
```

### 1.2 Add GitHub Secrets

Go to: **Settings → Secrets and variables → Actions**

Add these secrets:

```
ANTHROPIC_API_KEY           = sk-ant-...
AWS_REGION                  = us-east-1
AWS_ACCESS_KEY_ID           = (from Pluralsight console)
AWS_SECRET_ACCESS_KEY       = (from Pluralsight console)
```

**Get AWS credentials from Pluralsight:**
1. Log into your lab
2. AWS console appears in browser
3. Click your name → "Security credentials"
4. Copy Access Key ID and Secret Access Key

---

## Step 2: AWS Setup (30 minutes)

### 2.1 Create S3 Bucket

```bash
# Run setup script
bash infra/s3-setup.sh

# Save bucket name (output shows it)
# Add to GitHub Secrets as: AWS_S3_BUCKET
```

### 2.2 Create DynamoDB Tables (Optional for demo)

```bash
# Create tables (optional - not needed for basic demo)
bash infra/dynamodb-setup.sh
```

---

## Step 3: Test Locally (30 minutes)

### 3.1 Install Dependencies

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3.2 Create .env File

```bash
cp .env.example .env

# Edit .env and add your API keys:
# ANTHROPIC_API_KEY=sk-ant-...
# AWS_REGION=us-east-1
# AWS_ACCESS_KEY_ID=...
# AWS_SECRET_ACCESS_KEY=...
```

### 3.3 Run Agent Locally

```bash
# Test basic investigation
python src/agent/rca_agent.py \
  --alert-id alert-001 \
  --scenario high-cpu \
  --output reports/test-report.json

# Check output
cat reports/test-report.json
```

### 3.4 Generate Report

```bash
# Convert JSON to markdown
python src/utils/report_generator.py \
  --input reports/test-report.json \
  --output reports/test-report.md

# View report
cat reports/test-report.md
```

### 3.5 Run Tests

```bash
# Run unit tests
pytest tests/test_agent.py -v
```

---

## Step 4: Deploy to GitHub Actions (30 minutes)

### 4.1 Trigger Workflow Manually

```bash
# Install GitHub CLI
brew install gh  # or your OS package manager

# Authenticate
gh auth login

# Trigger workflow
gh workflow run incident-simulation.yml \
  -f alert_id=alert-001 \
  -f scenario=high-cpu

# Watch it run
gh run watch
```

### 4.2 Check Results

```bash
# View issues created
gh issue list --label rca

# Download artifacts
gh run download

# Check logs
gh run view --log
```

### 4.3 Optional: Upload Reports to S3

```bash
# After workflow completes, reports are available as artifacts
# To upload to S3:
aws s3 cp reports/ s3://your-bucket-name/demo/ --recursive
```

---

## Demo Script (Show Your Friends/Interviewers)

```bash
# 1. Show repo structure
tree -L 2 sre-agent-rca/

# 2. Show workflows
open https://github.com/YOUR_USER/sre-agent-rca/actions

# 3. Trigger investigation
gh workflow run incident-simulation.yml \
  -f alert_id=alert-001 \
  -f scenario=high-cpu

# 4. Watch in real-time
gh run watch

# 5. Check generated GitHub Issue
gh issue list --label rca
gh issue view 1

# 6. Show the report
cat reports/alert-001/report.md
```

---

## Troubleshooting

### Issue: API Key not found
```bash
# Verify .env exists and has correct key
cat .env | grep ANTHROPIC_API_KEY

# Or set directly
export ANTHROPIC_API_KEY=sk-ant-...
python src/agent/rca_agent.py ...
```

### Issue: AWS credentials fail
```bash
# Test AWS connection
aws sts get-caller-identity

# If fails, re-add credentials from Pluralsight console
```

### Issue: GitHub Actions fails
```bash
# Check secrets are added
gh secret list

# View workflow logs
gh run view --log

# Re-run with debug
gh run view RUN_ID --log --verbose
```

### Issue: Python version mismatch
```bash
# Use Python 3.11+
python --version

# If needed, install specific version
brew install python@3.11
```

---

## What You Now Have

✅ Local RCA agent (runs on your machine)
✅ GitHub Actions workflows (auto-trigger investigations)
✅ AWS integration (S3 storage for reports)
✅ Automated GitHub Issues (incident reports)
✅ Full test suite
✅ Production-ready code

---

## Next: Portfolio Presentation

### Update README with live badges

Add to top of README.md:

```markdown
[![Incident Simulation](https://github.com/YOUR_USER/sre-agent-rca/actions/workflows/incident-simulation.yml/badge.svg)](https://github.com/YOUR_USER/sre-agent-rca/actions)

**Latest RCA Reports**: [View All Issues](https://github.com/YOUR_USER/sre-agent-rca/issues?q=label%3Arca)
```

### Share on LinkedIn

```
🤖 Just built an AI-powered SRE incident response agent!

Problem: Traditional incident response takes 45+ minutes
Solution: Claude API + GitHub Actions = 2-minute RCA

Key features:
✅ Automated root cause analysis
✅ Correlates metrics, logs, deployments
✅ Proposes dual solutions (restore + prevent)
✅ GitHub Issues integration
✅ Fully open source

Live demo: [Link to repo]

#SRE #DevOps #AI #GitHub #AWS
```

---

## Files to Keep Safe

- ✅ `.env` - Never commit (in .gitignore)
- ✅ AWS credentials - Use Pluralsight sandbox only
- ✅ API keys - Store in GitHub Secrets, not code

---

**You're ready! Start with Step 1 and work through Step 4.**

**Total time: ~2.5 hours**
**Remaining sandbox time: 1.5 hours buffer for troubleshooting**

Questions? Check GitHub Issues or refer to inline code comments.
