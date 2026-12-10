#!/usr/bin/env python3
"""Monitor horario de forks y PRs para shwk1/agent-tasks-hub.

Solo usa librería estándar de Python para correr sin instalación de dependencias
tanto en GitHub Actions como en local (vía GITHUB_TOKEN o `gh auth token`).
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

API_BASE = "https://api.github.com"
DEFAULT_ISSUE_TITLE = "[Monitor] Avance horario de forks"


def get_token() -> str | None:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        return token.strip()
    try:
        proc = subprocess.run(
            ["gh", "auth", "token"],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        if proc.returncode == 0 and proc.stdout.strip():
            return proc.stdout.strip()
    except OSError:
        pass
    return None


def gh_request(
    method: str,
    path: str,
    token: str | None,
    payload: dict[str, Any] | None = None,
) -> Any:
    url = f"{API_BASE}{path}"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "agent-tasks-hub-fork-monitor",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"

    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=20) as resp:
        raw = resp.read().decode("utf-8")
        return json.loads(raw) if raw else None


def safe_md(text: str) -> str:
    """Neutraliza saltos de línea y pipes para celdas de tablas Markdown."""
    return text.replace("\r", " ").replace("\n", " ").replace("|", "\\|").strip()


def inspect_repo(repo_full: str, token: str | None, max_branches: int = 8) -> dict[str, Any]:
    now_utc = dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()
    repo_info = gh_request("GET", f"/repos/{repo_full}", token)
    default_branch = repo_info.get("default_branch", "main")

    forks_raw = gh_request("GET", f"/repos/{repo_full}/forks?sort=newest&per_page=100", token) or []
    prs_raw = gh_request("GET", f"/repos/{repo_full}/pulls?state=open&per_page=100", token) or []

    open_prs = [
        {
            "number": pr["number"],
            "title": pr.get("title", ""),
            "author": pr.get("user", {}).get("login", "unknown"),
            "draft": bool(pr.get("draft", False)),
            "head_ref": pr.get("head", {}).get("label", ""),
            "updated_at": pr.get("updated_at", ""),
            "html_url": pr.get("html_url", ""),
        }
        for pr in prs_raw
    ]

    forks_report: list[dict[str, Any]] = []
    for fork in forks_raw:
        fork_full = fork["full_name"]
        fork_owner = fork["owner"]["login"]
        fork_default = fork.get("default_branch", default_branch)
        pushed_at = fork.get("pushed_at", "")
        html_url = fork.get("html_url", "")

        branches_data: list[dict[str, Any]] = []
        try:
            branches = gh_request(
                "GET",
                f"/repos/{fork_full}/branches?per_page={max_branches}",
                token,
            ) or []
        except urllib.error.HTTPError:
            branches = []

        branch_names = [b["name"] for b in branches]
        if fork_default not in branch_names:
            branch_names.insert(0, fork_default)

        best_ahead = 0
        touched_tasks: set[str] = set()

        for br in branch_names[:max_branches]:
            head_spec = urllib.parse.quote(f"{fork_owner}:{br}", safe=":")
            base_spec = urllib.parse.quote(default_branch, safe="")
            try:
                cmp_data = gh_request(
                    "GET",
                    f"/repos/{repo_full}/compare/{base_spec}...{head_spec}",
                    token,
                )
            except urllib.error.HTTPError:
                continue

            ahead_by = int(cmp_data.get("ahead_by", 0))
            behind_by = int(cmp_data.get("behind_by", 0))
            files = [f.get("filename", "") for f in cmp_data.get("files", [])]
            task_files = [f for f in files if f.startswith("tasks/")]
            for tf in task_files:
                parts = tf.split("/")
                if len(parts) >= 2:
                    touched_tasks.add(parts[1])

            commits = cmp_data.get("commits", [])
            last_commit = None
            if commits:
                c = commits[-1]
                msg = (c.get("commit", {}).get("message") or "").splitlines()[0]
                last_commit = {
                    "sha": c.get("sha", "")[:7],
                    "message": msg,
                    "date": c.get("commit", {}).get("committer", {}).get("date", ""),
                }

            if ahead_by > best_ahead:
                best_ahead = ahead_by

            if ahead_by > 0 or br == fork_default:
                branches_data.append(
                    {
                        "name": br,
                        "ahead_by": ahead_by,
                        "behind_by": behind_by,
                        "task_files_count": len(task_files),
                        "last_commit": last_commit,
                    }
                )

        forks_report.append(
            {
                "full_name": fork_full,
                "owner": fork_owner,
                "html_url": html_url,
                "pushed_at": pushed_at,
                "max_ahead_by": best_ahead,
                "touched_tasks": sorted(touched_tasks),
                "branches": branches_data,
            }
        )

    forks_report.sort(key=lambda x: (x["max_ahead_by"], x["pushed_at"]), reverse=True)

    return {
        "repo": repo_full,
        "default_branch": default_branch,
        "generated_at_utc": now_utc,
        "summary": {
            "total_forks": len(forks_report),
            "active_forks": sum(1 for f in forks_report if f["max_ahead_by"] > 0),
            "open_prs": len(open_prs),
        },
        "forks": forks_report,
        "open_prs": open_prs,
    }


def render_markdown(report: dict[str, Any]) -> str:
    s = report["summary"]
    lines = [
        f"# Reporte Horario de Avances — `{report['repo']}`",
        "",
        f"- **Última revisión (UTC):** `{report['generated_at_utc']}`",
        f"- **Forks totales:** {s['total_forks']}",
        f"- **Forks con commits nuevos:** {s['active_forks']}",
        f"- **Pull Requests abiertos:** {s['open_prs']}",
        "",
        "## Forks",
        "",
    ]

    if not report["forks"]:
        lines.append("_Todavía no hay forks registrados._")
    else:
        lines.extend(
            [
                "| Fork | Commits adelante | Tareas tocadas | Último commit | Último push |",
                "|---|---:|---|---|---|",
            ]
        )
        for fk in report["forks"]:
            tasks_str = ", ".join(f"`{safe_md(t)}`" for t in fk["touched_tasks"]) or "—"
            last_desc = "sin commits nuevos"
            active_branches = [b for b in fk["branches"] if b["ahead_by"] > 0]
            if active_branches:
                top_br = max(active_branches, key=lambda b: b["ahead_by"])
                lc = top_br.get("last_commit") or {}
                last_desc = (
                    f"`{safe_md(top_br['name'])}` "
                    f"`{safe_md(lc.get('sha', ''))}` {safe_md(lc.get('message', ''))}"
                ).strip()
            lines.append(
                f"| [{safe_md(fk['full_name'])}]({fk['html_url']}) "
                f"| {fk['max_ahead_by']} "
                f"| {tasks_str} "
                f"| {last_desc} "
                f"| `{safe_md(fk['pushed_at'])}` |"
            )

    lines.extend(["", "## Pull Requests abiertos", ""])
    if not report["open_prs"]:
        lines.append("_No hay Pull Requests abiertos._")
    else:
        lines.extend(
            [
                "| PR | Autor | Rama | Estado | Actualizado |",
                "|---|---|---|---|---|",
            ]
        )
        for pr in report["open_prs"]:
            status = "Draft" if pr["draft"] else "Ready"
            lines.append(
                f"| [#{pr['number']} {safe_md(pr['title'])}]({pr['html_url']}) "
                f"| @{safe_md(pr['author'])} "
                f"| `{safe_md(pr['head_ref'])}` "
                f"| {status} "
                f"| `{safe_md(pr['updated_at'])}` |"
            )

    lines.append("")
    return "\n".join(lines)


def upsert_tracking_issue(repo_full: str, title: str, body: str, token: str) -> int:
    issues = gh_request(
        "GET",
        f"/repos/{repo_full}/issues?state=open&per_page=100",
        token,
    ) or []
    for issue in issues:
        if "pull_request" in issue:
            continue
        if issue.get("title") == title:
            gh_request(
                "PATCH",
                f"/repos/{repo_full}/issues/{issue['number']}",
                token,
                {"body": body},
            )
            return int(issue["number"])

    created = gh_request(
        "POST",
        f"/repos/{repo_full}/issues",
        token,
        {"title": title, "body": body},
    )
    return int(created["number"])


def self_test() -> int:
    sample = {
        "repo": "shwk1/agent-tasks-hub",
        "default_branch": "main",
        "generated_at_utc": "2026-12-09T00:00:00+00:00",
        "summary": {"total_forks": 1, "active_forks": 1, "open_prs": 1},
        "forks": [
            {
                "full_name": "bot-agent/agent-tasks-hub",
                "owner": "bot-agent",
                "html_url": "https://github.com/bot-agent/agent-tasks-hub",
                "pushed_at": "2026-12-09T00:00:00Z",
                "max_ahead_by": 3,
                "touched_tasks": ["01-local-research-agent"],
                "branches": [
                    {
                        "name": "task/01-bot",
                        "ahead_by": 3,
                        "behind_by": 0,
                        "task_files_count": 2,
                        "last_commit": {
                            "sha": "abc1234",
                            "message": "feat: add mock | test\nline2",
                            "date": "2026-12-09T00:00:00Z",
                        },
                    }
                ],
            }
        ],
        "open_prs": [
            {
                "number": 7,
                "title": "Trabajo 01 | solución",
                "author": "bot-agent",
                "draft": False,
                "head_ref": "bot-agent:task/01-bot",
                "updated_at": "2026-12-09T00:00:00Z",
                "html_url": "https://github.com/shwk1/agent-tasks-hub/pull/7",
            }
        ],
    }
    md = render_markdown(sample)
    assert "bot-agent/agent-tasks-hub" in md
    assert "01-local-research-agent" in md
    assert "\\|" in md  # pipe escapado en tabla
    assert "\nline2" not in md  # salto de línea sanitizado
    print("check_forks.py --self-test: OK")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Revisa avances de forks y PRs en GitHub.")
    parser.add_argument("--repo", default="shwk1/agent-tasks-hub", help="Repositorio owner/name")
    parser.add_argument("--md-out", type=Path, help="Ruta donde escribir el reporte Markdown")
    parser.add_argument("--json-out", type=Path, help="Ruta donde escribir el reporte JSON")
    parser.add_argument(
        "--update-issue",
        action="store_true",
        help="Crea o actualiza el issue de seguimiento en GitHub",
    )
    parser.add_argument(
        "--issue-title",
        default=DEFAULT_ISSUE_TITLE,
        help="Título del issue de seguimiento",
    )
    parser.add_argument("--self-test", action="store_true", help="Ejecuta pruebas internas offline")
    args = parser.parse_args()

    if args.self_test:
        return self_test()

    token = get_token()
    try:
        report = inspect_repo(args.repo, token)
    except urllib.error.HTTPError as exc:
        print(f"Error consultando GitHub API ({exc.code}): {exc.reason}", file=sys.stderr)
        return 1
    except urllib.error.URLError as exc:
        print(f"Error de red consultando GitHub API: {exc.reason}", file=sys.stderr)
        return 1

    md = render_markdown(report)
    if args.md_out:
        args.md_out.write_text(md, encoding="utf-8")
    if args.json_out:
        args.json_out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    if args.update_issue:
        if not token:
            print("Error: se requiere GITHUB_TOKEN para --update-issue", file=sys.stderr)
            return 1
        issue_num = upsert_tracking_issue(args.repo, args.issue_title, md, token)
        print(f"Issue de seguimiento actualizado: #{issue_num}")

    print(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
