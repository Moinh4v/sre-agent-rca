# Deployment Checklist - SRE RCA Agent

Copy and paste this for tracking your deployment progress.

---

## Phase 1: Local Development & Testing (45 min)

- [ ] Clone/download project to local machine
- [ ] Create Python virtual environment
- [ ] Install requirements: `pip install -r requirements.txt`
- [ ] Copy `.env.example` to `.env`
- [ ] Add `ANTHROPIC_API_KEY` to `.env`
- [ ] Test agent locally: `python src/agent/rca_agent.py --alert-id alert-001 --scenario high-cpu`
- [ ] Verify output JSON: `cat reports/test-report.json`
- [ ] Run unit tests: `pytest tests/test_agent.py -v`
- [ ] Generate markdown report: `python src/utils/report_generator.py --input ... --output ...`
- [ ] Read and understand `QUICKSTART.md`
- [ ] Review `PROJECT_SUMMARY.md`

**Checkpoint**: ✅ Agent works locally, tests pass, can generate reports

---

## Phase 2: GitHub Setup (20 min)

- [ ] Create new GitHub repository: `sre-agent-rca`
- [ ] Make it public (for portfolio)
- [ ] Clone locally
- [ ] Copy all project files to repo
- [ ] Create initial commit: `git add . && git commit -m "Initial: SRE RCA Agent"`
- [ ] Push to GitHub: `git push -u origin main`
- [ ] Verify files appear on GitHub

**Checkpoint**: ✅ Project on GitHub, workflows visible

---

## Phase 3: GitHub Secrets (10 min)

In **Repository → Settings → Secrets and variables → Actions**:

- [ ] Add secret: `ANTHROPIC_API_KEY` = your key
- [ ] Add secret: `AWS_REGION` = `us-east-1`
- [ ] Add secret: `AWS_ACCESS_KEY_ID` = (from Pluralsight)
- [ ] Add secret: `AWS_SECRET_ACCESS_KEY` = (from Pluralsight)
- [ ] Verify all secrets added: `gh secret list`

**Checkpoint**: ✅ All secrets configured, no errors

---

## Phase 4: AWS Infrastructure (20 min)

In your Pluralsight AWS sandbox:

- [ ] Open AWS Console
- [ ] Run S3 setup: `bash infra/s3-setup.sh`
- [ ] Save bucket name
- [ ] Add to GitHub Secrets: `AWS_S3_BUCKET` = bucket name
- [ ] (Optional) Run DynamoDB setup: `bash infra/dynamodb-setup.sh`
- [ ] Test AWS connectivity: `aws sts get-caller-identity`

**Checkpoint**: ✅ S3 bucket created, DynamoDB tables optional

---

## Phase 5: GitHub Actions Testing (15 min)

- [ ] Navigate to Actions tab in your repo
- [ ] See workflows: `incident-simulation.yml`, `daily-demo.yml`
- [ ] Click "Run workflow" for `incident-simulation.yml`
- [ ] Enter parameters:
  - alert_id: `alert-001`
  - scenario: `high-cpu`
- [ ] Click "Run workflow" button
- [ ] Watch execution in real-time
- [ ] Wait for completion (2-5 min)

**Checkpoint**: ✅ Workflow runs successfully

---

## Phase 6: Verify Workflow Output (10 min)

After workflow completes:

- [ ] Check GitHub Issues: `gh issue list --label rca`
- [ ] Open generated issue to see RCA report
- [ ] Download artifacts: `gh run download`
- [ ] Verify JSON report: `cat reports/*/rca_report.json`
- [ ] Verify markdown report: `cat reports/*/report.md`

**Checkpoint**: ✅ All outputs generated correctly

---

## Phase 7: Documentation & Polish (15 min)

- [ ] Update README.md with your details:
  - [ ] Add GitHub badge
  - [ ] Add link to your name/LinkedIn
  - [ ] Customize with your services
- [ ] Review all markdown files for accuracy
- [ ] Add any custom scenarios for your use case
- [ ] Final commit: `git add . && git commit -m "Final: Ready for showcase"`
- [ ] Push: `git push`

**Checkpoint**: ✅ Documentation complete, repo polished

---

## Phase 8: Portfolio Presentation (Optional - 10 min)

- [ ] Create LinkedIn post with project link
- [ ] Share with network
- [ ] Add to personal portfolio website
- [ ] Add to resume/CV
- [ ] Prepare 2-minute elevator pitch

**Example pitch**:
```
"I built an AI-powered incident response agent using Claude API. 
Instead of manually investigating alerts, the agent automatically:
1. Gathers data from metrics, logs, deployments
2. Correlates findings to identify root causes
3. Proposes both immediate and permanent fixes
4. Creates incident reports automatically

This reduces diagnosis time from 45 minutes to 2 minutes and 
prevents recurring issues by fixing root causes instead of symptoms."
```

**Checkpoint**: ✅ Project showcased to network

---

## Testing Different Scenarios

Try running these to test different incident types:

```bash
# 1. High CPU scenario
gh workflow run incident-simulation.yml -f scenario=high-cpu

# 2. Memory leak scenario
gh workflow run incident-simulation.yml -f scenario=memory-leak

# 3. Database slow scenario
gh workflow run incident-simulation.yml -f scenario=database-slow

# 4. Deployment failure scenario
gh workflow run incident-simulation.yml -f scenario=deployment-failure
```

Check results and compare how agent handles different scenarios.

---

## Troubleshooting Guide

### ❌ Workflow fails: "API key not found"
✅ Solution: Verify `ANTHROPIC_API_KEY` secret is added
```bash
gh secret list | grep ANTHROPIC
```

### ❌ AWS commands fail
✅ Solution: Check credentials with:
```bash
aws sts get-caller-identity
```
If fails, copy credentials from Pluralsight AWS console again.

### ❌ Python import errors
✅ Solution: Reinstall requirements
```bash
pip install --upgrade -r requirements.txt
```

### ❌ GitHub Actions shows: "Too many requests"
✅ Solution: Wait 60 seconds, API is rate-limited. Try again.

### ❌ Workflow artifact empty
✅ Solution: Check logs for errors:
```bash
gh run view RUN_ID --log
```

---

## Final Verification Checklist

- [ ] Agent runs locally without errors
- [ ] Tests pass: `pytest tests/ -v`
- [ ] GitHub Actions workflow executes
- [ ] GitHub Issue created automatically
- [ ] S3 bucket stores reports (if configured)
- [ ] No hardcoded credentials in code
- [ ] `.env` is in `.gitignore`
- [ ] README.md is polished and clear
- [ ] Project compiles/runs as documented
- [ ] 2-minute pitch prepared

---

## Time Budget

```
Total: ~2.5 hours of your 4-hour sandbox

Phase 1 (Local Dev)       45 min
Phase 2 (GitHub Setup)    20 min
Phase 3 (Secrets)         10 min
Phase 4 (AWS Infra)       20 min
Phase 5 (Actions Test)    15 min
Phase 6 (Verify Output)   10 min
Phase 7 (Polish)          15 min
Phase 8 (Showcase)        10 min
                         --------
                        TOTAL: 145 min (2.4 hours)

Remaining buffer: 1.6 hours for troubleshooting/customization
```

---

## Success Criteria

✅ Agent investigates alerts automatically
✅ GitHub Actions workflows run successfully  
✅ RCA reports generated and viewable
✅ GitHub Issues created with findings
✅ Project on GitHub public repo
✅ Code is clean and well-documented
✅ No credentials exposed
✅ Can explain the project in 2 minutes

---

## Congratulations! 🎉

When all checkboxes are marked, you have:

✅ A working SRE incident response agent
✅ Production-ready code on GitHub
✅ CI/CD pipeline configured
✅ AWS integration working
✅ Portfolio piece to showcase
✅ Interview talking points

**You're ready to show this to hiring managers, colleagues, and your network!**

---

Next: Go to **QUICKSTART.md** to get started!
