#!/usr/bin/env python3
"""Auditor estático de configuraciones NixOS/Flakes: puertos, binds, secretos y opciones riesgosas.

Solo lee archivos `.nix` como texto: nunca evalúa ni ejecuta Nix y no requiere sudo.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

SEVERITIES = ("CRITICAL", "WARNING", "INFO")
EXCLUDED_DIRS = {".git", "result", "node_modules", ".direnv"}
SENSITIVE_PORTS = {2375: "Docker API sin TLS", 3306: "MySQL", 5432: "PostgreSQL", 6379: "Redis",
                   9200: "Elasticsearch", 11211: "Memcached", 27017: "MongoDB"}

TOKEN_PATTERNS = [
    ("github-token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}")),
    ("github-pat", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}")),
    ("openai-style-key", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}")),
    ("private-key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
]
# Atributos con contraseña en claro: `password = "..."`, `initialPassword`, `db_password`, `apiToken`...
PLAINTEXT_SECRET = re.compile(
    r"(?P<key>[A-Za-z0-9_.\-]*(?:password|passwd|secret|token|apikey|api_key))\s*=\s*\"(?P<val>[^\"]*)\"",
    re.IGNORECASE,
)
SAFE_SECRET_KEY = re.compile(r"(?:file|path|hashedpassword|command|cmd)$", re.IGNORECASE)


def strip_comments(text: str) -> str:
    """Sustituye comentarios Nix (# y /* */) por espacios, respetando strings y conservando posiciones."""
    out: list[str] = []
    i, n, state = 0, len(text), None
    while i < n:
        c = text[i]
        if state is None:
            if c == "#":
                state = "line"
                out.append(" ")
            elif text.startswith("/*", i):
                state = "block"
                out.append("  ")
                i += 2
                continue
            elif c == '"':
                state = "dq"
                out.append(c)
            elif text.startswith("''", i):
                state = "sq"
                out.append("''")
                i += 2
                continue
            else:
                out.append(c)
        elif state == "line":
            if c == "\n":
                state = None
            out.append(c if c == "\n" else " ")
        elif state == "block":
            if text.startswith("*/", i):
                state = None
                out.append("  ")
                i += 2
                continue
            out.append(c if c == "\n" else " ")
        elif state == "dq":
            if c == "\\" and i + 1 < n:
                out.append(text[i:i + 2])
                i += 2
                continue
            if c == '"':
                state = None
            out.append(c)
        else:  # string indentado ''...''
            if text.startswith("'''", i) or text.startswith("''$", i) or text.startswith("''\\", i):
                out.append(text[i:i + 3])  # escapes de '' strings
                i += 3
                continue
            if text.startswith("''", i):
                state = None
                out.append("''")
                i += 2
                continue
            out.append(c)
        i += 1
    return "".join(out)


def mask(secret: str) -> str:
    return secret[:4] + "…" + f"({len(secret)} chars)" if len(secret) > 4 else "****"


def _line_of(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


def _one_line(s: str, limit: int = 120) -> str:
    s = re.sub(r"\s+", " ", s).strip()
    return s if len(s) <= limit else s[: limit - 1] + "…"


def audit_text(text: str, rel: str) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []

    def add(sev: str, rule: str, pos: int, msg: str, evidence: str, src: str) -> None:
        findings.append({"severity": sev, "rule": rule, "file": rel, "line": _line_of(src, pos),
                         "message": msg, "evidence": _one_line(evidence)})

    # Secretos: se buscan también en comentarios (un token comentado sigue filtrado en git).
    for rule, pat in TOKEN_PATTERNS:
        for m in pat.finditer(text):
            add("CRITICAL", rule, m.start(), "Posible secreto hardcodeado", mask(m.group(0)), text)

    code = strip_comments(text)
    for m in PLAINTEXT_SECRET.finditer(code):
        key, val = m.group("key"), m.group("val")
        last = key.rsplit(".", 1)[-1]
        if any(pat.search(val) for _, pat in TOKEN_PATTERNS):
            continue  # ya reportado como token
        if not val or SAFE_SECRET_KEY.search(last) or val.startswith(("${", "/", "$__file{", "$__env{")):  # interpolación, ruta o proveedor de secretos
            continue
        add("CRITICAL", "plaintext-password", m.start(),
            f"Credencial en texto plano en `{last}` (quedará legible en /nix/store)",
            f'{key} = "{mask(val)}"', code)

    for m in re.finditer(r"allowed(TCP|UDP)Ports\s*=\s*\[(.*?)\]", code, re.DOTALL):
        proto, body = m.group(1), m.group(2)
        items = body.split()
        if not items:
            continue
        ports = [int(x) for x in items if x.isdigit()]
        sensitive = [f"{p} ({SENSITIVE_PORTS[p]})" for p in ports if p in SENSITIVE_PORTS]
        if sensitive:
            add("CRITICAL", f"open-{proto.lower()}-port", m.start(),
                f"Puertos {proto} sensibles abiertos en el firewall: {', '.join(sensitive)}", m.group(0), code)
        add("WARNING", f"open-{proto.lower()}-port", m.start(),
            f"Puertos {proto} abiertos: {', '.join(items)}", m.group(0), code)

    for m in re.finditer(r"allowed(TCP|UDP)PortRanges\s*=\s*\[(.*?)\]", code, re.DOTALL):
        ranges = re.findall(r"from\s*=\s*(\d+)\s*;\s*to\s*=\s*(\d+)", m.group(2))
        if ranges:
            desc = ", ".join(f"{a}-{b}" for a, b in ranges)
            add("WARNING", f"open-{m.group(1).lower()}-range", m.start(),
                f"Rangos de puertos {m.group(1)} abiertos: {desc}", m.group(0), code)

    for m in re.finditer(r"\"(?:0\.0\.0\.0|::|\[::\])(?::\d+)?\"", code):
        add("WARNING", "bind-all-interfaces", m.start(),
            "Servicio escuchando en todas las interfaces (0.0.0.0 / ::)",
            code[code.rfind("\n", 0, m.start()) + 1: m.end() + 1], code)

    simple_rules = [
        (r"openFirewall\s*=\s*true", "WARNING", "open-firewall", "Un servicio abre automáticamente su puerto"),
        (r"firewall\.enable\s*=\s*false|firewall\s*=\s*\{[^}]*?(?<![\w.])enable\s*=\s*false",
         "WARNING", "firewall-disabled", "Firewall deshabilitado"),
        (r"permitRootLogin\s*=\s*\"yes\"", "WARNING", "ssh-root-login", "SSH permite login directo de root"),
        (r"PasswordAuthentication\s*=\s*true", "WARNING", "ssh-password-auth", "SSH acepta autenticación por contraseña"),
        (r"allowUnfree\s*=\s*true", "INFO", "allow-unfree", "Se permiten paquetes no libres (allowUnfree)"),
    ]
    for pattern, sev, rule, msg in simple_rules:
        for m in re.finditer(pattern, code, re.IGNORECASE | re.DOTALL):
            add(sev, rule, m.start(), msg, m.group(0), code)

    return findings


def iter_nix_files(root: Path):
    if root.is_file():
        yield root
        return
    for base, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in EXCLUDED_DIRS)
        for name in sorted(files):
            p = Path(base) / name
            if name.endswith(".nix") and not p.is_symlink():
                yield p


def audit_path(root: Path) -> dict[str, Any]:
    if not root.exists():
        raise FileNotFoundError(f"No existe la ruta: {root}")
    findings: list[dict[str, Any]] = []
    scanned = 0
    for path in iter_nix_files(root):
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        scanned += 1
        rel = path.name if root.is_file() else path.relative_to(root).as_posix()
        findings.extend(audit_text(text, rel))
    order = {s: i for i, s in enumerate(SEVERITIES)}
    findings.sort(key=lambda f: (order[f["severity"]], f["file"], f["line"], f["rule"]))
    return {
        "path": str(root),
        "files_scanned": scanned,
        "summary": {s: sum(1 for f in findings if f["severity"] == s) for s in SEVERITIES},
        "findings": findings,
    }


def render_markdown(report: dict[str, Any]) -> str:
    s = report["summary"]
    lines = [
        "# Auditoría estática NixOS",
        "",
        f"- **Ruta:** `{report['path']}`",
        f"- **Archivos .nix analizados:** {report['files_scanned']}",
        f"- **Hallazgos:** {s['CRITICAL']} CRITICAL · {s['WARNING']} WARNING · {s['INFO']} INFO",
        "",
    ]
    if not report["findings"]:
        return "\n".join(lines + ["_Sin hallazgos._", ""])
    lines += ["| Severidad | Regla | Ubicación | Detalle | Evidencia |", "|---|---|---|---|---|"]
    esc = lambda t: str(t).replace("|", "\\|").replace("`", "'")  # noqa: E731
    for f in report["findings"]:
        lines.append(f"| {f['severity']} | `{f['rule']}` | `{esc(f['file'])}:{f['line']}` "
                     f"| {esc(f['message'])} | `{esc(f['evidence'])}` |")
    return "\n".join(lines + [""])


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Auditoría estática de seguridad para configs NixOS/Flakes.")
    p.add_argument("--path", type=Path, required=True, help="Directorio del flake o archivo .nix")
    p.add_argument("--format", choices=["markdown", "json"], default="markdown")
    p.add_argument("--fail-on", choices=["CRITICAL", "WARNING", "INFO"],
                   help="Sale con código 1 si hay hallazgos de esta severidad o superior (útil en CI)")
    args = p.parse_args(argv)
    try:
        report = audit_path(args.path)
    except FileNotFoundError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False) if args.format == "json" else render_markdown(report))
    if args.fail_on:
        threshold = SEVERITIES.index(args.fail_on)
        if any(SEVERITIES.index(f["severity"]) <= threshold for f in report["findings"]):
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
