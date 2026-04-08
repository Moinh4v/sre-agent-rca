# Quick Start - 5 Minutes to First RCA

Want to see it in action RIGHT NOW? Follow this.

## Prerequisites
- Python 3.11+
- `ANTHROPIC_API_KEY` set in environment

## Run Locally (2 min)

```bash
# 1. Install dependencies
pip install anthropic

# 2. Set your API key
export ANTHROPIC_API_KEY=sk-ant-...

# 3. Run investigation
python src/agent/rca_agent.py \
  --alert-id alert-001 \
  --scenario high-cpu \
  --output demo.json

# 4. See results
cat demo.json | python -m json.tool
```

## Expected Output

```json
{
  "status": "complete",
  "alert_id": "alert-001",
  "scenario": "high-cpu",
  "findings": "[Detailed RCA findings from Claude]",
  "timestamp": "2024-01-15T...",
  "status": "complete"
}
```

## Deploy to GitHub Actions (3 min)

1. Push to GitHub:
```bash
git add .
git commit -m "SRE RCA Agent ready"
git push origin main
```

2. Add secrets to repo:
   - Go to Settings → Secrets
   - Add: `ANTHROPIC_API_KEY`

3. Trigger workflow:
```bash
gh workflow run incident-simulation.yml
```

4. Watch it run:
```bash
gh run watch
```

## What Just Happened

✅ Claude investigated an alert
✅ Used 10+ diagnostic tools to understand issue
✅ Identified root cause (not symptom)
✅ Proposed both short-term and long-term fixes
✅ Generated report
✅ Created GitHub Issue automatically

## Next Steps

1. **Read the full docs**: [SETUP.md](./SETUP.md)
2. **Understand the code**: [src/agent/rca_agent.py](./src/agent/rca_agent.py)
3. **Customize for your services**: Add your own alert data
4. **Deploy to production**: Use AWS Lambda

## Scenarios to Try

```bash
# Try different incident types
python src/agent/rca_agent.py --scenario memory-leak
python src/agent/rca_agent.py --scenario database-slow
python src/agent/rca_agent.py --scenario deployment-failure
```

---

**That's it!** You now have an AI incident response agent. 🎉

For detailed setup and customization, see [SETUP.md](./SETUP.md).
