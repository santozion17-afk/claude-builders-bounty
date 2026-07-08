#!/usr/bin/env python3
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path


REQUIRED_NODES = {
    "Weekly Friday Trigger": "n8n-nodes-base.scheduleTrigger",
    "Build Config": "n8n-nodes-base.code",
    "Fetch Commits": "n8n-nodes-base.httpRequest",
    "Fetch Closed Issues": "n8n-nodes-base.httpRequest",
    "Fetch Merged PRs": "n8n-nodes-base.httpRequest",
    "Assemble Claude Request": "n8n-nodes-base.code",
    "Generate Claude Summary": "n8n-nodes-base.httpRequest",
    "Format Summary": "n8n-nodes-base.code",
    "Send Slack Or Discord Webhook": "n8n-nodes-base.httpRequest",
}

REQUIRED_ENV = ("GITHUB_REPO", "GITHUB_TOKEN", "ANTHROPIC_API_KEY")
WEBHOOK_ENV = ("SLACK_WEBHOOK_URL", "DISCORD_WEBHOOK_URL")


def emit(label: str, ok: bool, detail: str) -> bool:
    status = "ok" if ok else "fail"
    print(f"[{status}] {label}: {detail}")
    return ok


def load_workflow(path: Path) -> tuple[bool, dict]:
    try:
        workflow = json.loads(path.read_text())
    except FileNotFoundError:
        emit("workflow_json", False, f"missing file {path}")
        return False, {}
    except json.JSONDecodeError as exc:
        emit("workflow_json", False, f"invalid JSON at line {exc.lineno}: {exc.msg}")
        return False, {}

    nodes = workflow.get("nodes")
    if not isinstance(nodes, list):
        emit("workflow_json", False, "expected top-level nodes list")
        return False, workflow

    return emit("workflow_json", True, f"{path} parsed with {len(nodes)} nodes"), workflow


def validate_required_nodes(workflow: dict) -> bool:
    nodes = workflow.get("nodes") or []
    by_name = {node.get("name"): node.get("type") for node in nodes if isinstance(node, dict)}
    ok = True
    for name, expected_type in REQUIRED_NODES.items():
        actual_type = by_name.get(name)
        if actual_type != expected_type:
            ok = False
            emit("node", False, f"{name!r} expected {expected_type!r}, found {actual_type!r}")
        else:
            emit("node", True, f"{name} ({expected_type})")
    return ok


def validate_live_env() -> bool:
    ok = True
    for key in REQUIRED_ENV:
        present = bool(os.environ.get(key))
        ok = emit(key, present, "present" if present else "missing") and ok

    repo = os.environ.get("GITHUB_REPO", "")
    repo_ok = bool(re.fullmatch(r"[^/\s]+/[^/\s]+", repo))
    ok = emit("GITHUB_REPO_format", repo_ok, repo if repo_ok else "expected owner/repo") and ok

    webhook_values = {key: os.environ.get(key, "") for key in WEBHOOK_ENV}
    webhook_present = any(webhook_values.values())
    ok = emit("destination_webhook", webhook_present, "Slack or Discord webhook present" if webhook_present else "missing") and ok

    slack_url = webhook_values["SLACK_WEBHOOK_URL"]
    if slack_url:
        slack_ok = slack_url.startswith("https://hooks.slack.com/services/")
        ok = emit("SLACK_WEBHOOK_URL_format", slack_ok, "looks like Slack webhook" if slack_ok else "unexpected Slack webhook URL") and ok

    discord_url = webhook_values["DISCORD_WEBHOOK_URL"]
    if discord_url:
        discord_ok = discord_url.startswith("https://discord.com/api/webhooks/") or discord_url.startswith(
            "https://discordapp.com/api/webhooks/"
        )
        ok = emit("DISCORD_WEBHOOK_URL_format", discord_ok, "looks like Discord webhook" if discord_ok else "unexpected Discord webhook URL") and ok

    return ok


def validate_n8n_cli(timeout: int) -> bool:
    n8n = shutil.which("n8n")
    npx = shutil.which("npx")
    if n8n:
        command = [n8n, "--version"]
        label = "n8n"
    elif npx:
        command = [npx, "-y", "n8n", "--version"]
        label = "npx -y n8n"
    else:
        return emit("n8n_cli", False, "neither n8n nor npx is available")

    try:
        result = subprocess.run(
            command,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return emit("n8n_cli", False, f"{label} --version timed out after {timeout}s")

    output = (result.stdout.strip() or result.stderr.strip()).splitlines()
    version_line = output[-1] if output else "no version output"
    return emit("n8n_cli", result.returncode == 0, f"{label} --version -> {version_line}")


def print_live_commands(workflow_path: Path) -> None:
    print("\nNext live evidence steps:")
    print(f"1. python3 -m json.tool {workflow_path} >/tmp/weekly-dev-summary.workflow.validated.json")
    print(f"2. npx -y n8n import:workflow --input={workflow_path}")
    print("3. npx -y n8n start")
    print("4. Open n8n, execute the imported workflow once, and capture the successful execution screenshot.")
    print("5. Confirm the Slack or Discord delivery and attach that proof to the bounty PR.")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Block issue #5 live bounty submission until the workflow, credentials, webhook, and n8n CLI are ready."
    )
    parser.add_argument(
        "--workflow",
        type=Path,
        default=Path(__file__).with_name("weekly-dev-summary.workflow.json"),
        help="Path to the n8n workflow JSON.",
    )
    parser.add_argument(
        "--static-only",
        action="store_true",
        help="Only validate workflow JSON and required node names/types; skip live credentials and n8n CLI checks.",
    )
    parser.add_argument(
        "--skip-n8n-version",
        action="store_true",
        help="Skip the n8n CLI version probe while still checking live environment variables.",
    )
    parser.add_argument("--timeout", type=int, default=180, help="Seconds to wait for the n8n version probe.")
    args = parser.parse_args()

    workflow_ok, workflow = load_workflow(args.workflow)
    nodes_ok = validate_required_nodes(workflow) if workflow_ok else False
    live_env_ok = True if args.static_only else validate_live_env()
    if args.static_only or args.skip_n8n_version:
        n8n_ok = True
    elif live_env_ok:
        n8n_ok = validate_n8n_cli(args.timeout)
    else:
        n8n_ok = emit("n8n_cli", False, "skipped until live environment variables are present")

    ok = workflow_ok and nodes_ok and live_env_ok and n8n_ok
    print_live_commands(args.workflow)
    if ok:
        print("\npreflight=ready")
        return 0

    print("\npreflight=blocked")
    return 2


if __name__ == "__main__":
    sys.exit(main())
