# Testing Notes

## Static Checks

Run from this repository root:

```bash
python3 -m json.tool submissions/issue-5-weekly-dev-summary/weekly-dev-summary.workflow.json >/tmp/weekly-dev-summary.workflow.validated.json
python3 submissions/issue-5-weekly-dev-summary/live_evidence_preflight.py --static-only
```

Expected result: both commands exit with status `0`.

## Live Evidence Preflight

Run from this repository root after setting real credentials and a test webhook:

```bash
GITHUB_REPO=owner/repo \
GITHUB_TOKEN=... \
ANTHROPIC_API_KEY=... \
SLACK_WEBHOOK_URL=... \
python3 submissions/issue-5-weekly-dev-summary/live_evidence_preflight.py
```

Expected result: command exits with status `0` and prints `preflight=ready`.
If any required token, webhook, workflow node, or n8n CLI probe is missing, the command exits non-zero and prints `preflight=blocked`.

## n8n Import Check

1. Open n8n.
2. Import `weekly-dev-summary.workflow.json`.
3. Confirm the workflow contains:
   - `Weekly Friday Trigger`
   - `Build Config`
   - `Fetch Commits`
   - `Fetch Closed Issues`
   - `Fetch Merged PRs`
   - `Assemble Claude Request`
   - `Generate Claude Summary`
   - `Format Summary`
   - `Send Slack Or Discord Webhook`

## Live Execution Check

Use a test repository and webhook. The expected final result is one Slack or Discord message containing the generated weekly development summary.

Screenshot required for the bounty:

- Successful workflow execution in n8n.
- Optional second screenshot showing Slack or Discord delivery.
