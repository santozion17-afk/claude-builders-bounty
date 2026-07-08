# PR Notes For Issue #5

This submission targets issue `#5`: `WORKFLOW: n8n + Claude API - automated weekly dev summary`.

## Files

- `weekly-dev-summary.workflow.json`: importable n8n workflow.
- `README.md`: setup instructions in 5 steps.
- `live_evidence_preflight.py`: local gate for workflow structure, live credentials, webhook, and n8n CLI readiness.

## Acceptance Coverage

- Weekly Friday schedule at 17:00.
- GitHub commits fetched through `/repos/{owner}/{repo}/commits`.
- Closed issues fetched through GitHub issue search.
- Merged PRs fetched through GitHub issue search.
- Claude Messages API request assembled from weekly activity.
- Slack or Discord webhook delivery.
- Configurable `GITHUB_REPO`, destination webhook, `SUMMARY_LANGUAGE`, and `CLAUDE_MODEL`.

## Manual Verification Required

- Comment `/opire try` on the issue before submitting the PR.
- Run `python3 submissions/issue-5-weekly-dev-summary/live_evidence_preflight.py` with real credentials until it prints `preflight=ready`.
- Import the workflow into a real n8n instance.
- Configure `GITHUB_REPO`, `GITHUB_TOKEN`, `ANTHROPIC_API_KEY`, and either `SLACK_WEBHOOK_URL` or `DISCORD_WEBHOOK_URL`.
- Execute once and attach a screenshot showing successful execution.

## Model Caveat

The issue asks for `claude-sonnet-4-20250514`. The workflow defaults to that model to match the issue text, while allowing `CLAUDE_MODEL` override if the API rejects the retired model during live testing.
