# Weekly GitHub Dev Summary With Claude

Import `weekly-dev-summary.workflow.json` into n8n to generate a weekly narrative summary of a GitHub repository and send it to a Slack or Discord webhook.

## Setup In 5 Steps

1. Set environment variables: `GITHUB_REPO=owner/repo`, `GITHUB_TOKEN`, `ANTHROPIC_API_KEY`, `SLACK_WEBHOOK_URL` or `DISCORD_WEBHOOK_URL`, `SUMMARY_LANGUAGE=EN` or `FR`, and optionally `CLAUDE_MODEL`.
2. Run `python3 live_evidence_preflight.py` and fix any blocked checks before capturing bounty evidence.
3. Import `weekly-dev-summary.workflow.json` into n8n and confirm the schedule node is set for Friday at 5pm.
4. Run the workflow once manually and check that commits, closed issues, merged PRs, Claude output, and webhook delivery all succeed.
5. Activate the workflow and keep a screenshot of the successful execution for bounty submission.

## Variables

- `GITHUB_REPO`: repository in `owner/repo` format.
- `GITHUB_TOKEN`: GitHub token with read access to the repository.
- `ANTHROPIC_API_KEY`: Anthropic API key.
- `SLACK_WEBHOOK_URL` or `DISCORD_WEBHOOK_URL`: destination webhook.
- `SUMMARY_LANGUAGE`: `EN` or `FR`.
- `CLAUDE_MODEL`: defaults to `claude-sonnet-4-20250514` to match the bounty text.

## Evidence Preflight

Run this before taking bounty screenshots:

```bash
python3 live_evidence_preflight.py
```

For static review without secrets, run:

```bash
python3 live_evidence_preflight.py --static-only
```

## Model Note

The bounty specifies `claude-sonnet-4-20250514`. Anthropic's current API release notes say this model was retired on June 15, 2026, so keep the default for bounty compliance but override `CLAUDE_MODEL` with a current available model before live testing if the API rejects the requested model.
