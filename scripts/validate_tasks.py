#!/usr/bin/env python3
"""Valida la estructura de tareas, higiene de seguridad y tests de soluciones."""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TASKS_DIR = ROOT / "tasks"

SECRET_PATTERNS = [
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"gho_[A-Za-z0-9]{20,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY"),
]

FORBIDDEN_EXTS = {".gguf", ".safetensors", ".onnx"}
MAX_FILE_BYTES = 2 * 1024 * 1024  # 2 MiB


def validate_repo(tasks_dir: Path) -> list[str]:
    errors: list[str] = []
    if not tasks_dir.is_dir():
        return [f"No existe el directorio de tareas: {tasks_dir}"]

    task_dirs = sorted(p for p in tasks_dir.iterdir() if p.is_dir())
    if not task_dirs:
        return ["No se encontraron carpetas de tareas dentro de tasks/"]

    for task in task_dirs:
        spec = task / "SPEC.md"
        submission = task / "SUBMISSION.md"
        solution = task / "solution"
        if not spec.is_file() or spec.stat().st_size == 0:
            errors.append(f"{task.name}: falta SPEC.md o está vacío")
        if not submission.is_file() or submission.stat().st_size == 0:
            errors.append(f"{task.name}: falta SUBMISSION.md o está vacío")
        if not solution.is_dir():
            errors.append(f"{task.name}: falta directorio solution/")
            continue

        for file_path in solution.rglob("*"):
            if not file_path.is_file():
                continue
            if file_path.name == ".env" or file_path.name.startswith(".env."):
                errors.append(f"{file_path}: archivo .env prohibido")
            if file_path.suffix.lower() in FORBIDDEN_EXTS:
                errors.append(f"{file_path}: extensión binaria de modelo prohibida")
            if file_path.stat().st_size > MAX_FILE_BYTES:
                errors.append(f"{file_path}: excede el límite de {MAX_FILE_BYTES} bytes")
            try:
                content = file_path.read_text(encoding="utf-8", errors="ignore")
            except OSError as exc:
                errors.append(f"{file_path}: no se pudo leer ({exc})")
                continue
            for pat in SECRET_PATTERNS:
                if pat.search(content):
                    errors.append(f"{file_path}: posible secreto detectado ({pat.pattern})")

        # Si el agente agregó tests Python en solution/, ejecutarlos con unittest
        test_files = list(solution.rglob("test_*.py"))
        if test_files:
            proc = subprocess.run(
                [sys.executable, "-m", "unittest", "discover", "-s", str(solution), "-p", "test_*.py"],
                capture_output=True,
                text=True,
                timeout=120,
            )
            if proc.returncode != 0:
                errors.append(
                    f"{task.name}: fallaron los tests en solution/:\n{proc.stdout}\n{proc.stderr}"
                )

    return errors


def self_test() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp) / "tasks"
        t1 = base / "01-demo"
        (t1 / "solution").mkdir(parents=True)
        (t1 / "SPEC.md").write_text("# Demo\n", encoding="utf-8")
        (t1 / "SUBMISSION.md").write_text("# Entrega\n", encoding="utf-8")
        (t1 / "solution" / "test_ok.py").write_text(
            "import unittest\nclass T(unittest.TestCase):\n def test_a(self): self.assertEqual(1+1, 2)\n",
            encoding="utf-8",
        )
        errs = validate_repo(base)
        assert not errs, f"Se esperaba válido, pero falló: {errs}"

        (t1 / "solution" / ".env").write_text("TOKEN=123\n", encoding="utf-8")
        errs2 = validate_repo(base)
        assert any(".env" in e for e in errs2), f"Debió detectar .env: {errs2}"
    print("validate_tasks.py --self-test: OK")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Valida tareas y soluciones del repo.")
    parser.add_argument("--self-test", action="store_true", help="Ejecuta pruebas internas del validador.")
    args = parser.parse_args()

    if args.self_test:
        return self_test()

    errors = validate_repo(TASKS_DIR)
    if errors:
        print("ERRORES DE VALIDACIÓN:", file=sys.stderr)
        for err in errors:
            print(f" - {err}", file=sys.stderr)
        return 1

    task_count = len([p for p in TASKS_DIR.iterdir() if p.is_dir()])
    print(f"OK: {task_count} tareas validadas sin errores.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
