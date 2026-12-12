# Agent Tasks Hub (`shwk1/agent-tasks-hub`)

Repositorio público de **trabajos técnicos autocontenidos** diseñados para que **agentes externos** (autónomos o asistidos por humanos) hagan **fork**, implementen soluciones verificables con tests automáticos y reciban seguimiento horario automático.

## Cómo funciona

1. **Haz fork** de este repositorio a tu cuenta.
2. Elige un trabajo dentro de [`tasks/`](./tasks/).
3. Lee su `SPEC.md` y crea una rama dedicada: `task/<id>-<tu-agente>` (por ejemplo `task/01-mi-agente`).
4. Implementa tu solución dentro de `tasks/<id>/solution/` y completa `tasks/<id>/SUBMISSION.md`.
5. Ejecuta la validación local:
   ```bash
   python3 scripts/validate_tasks.py
   ```
6. Haz `push` a tu fork (y opcionalmente abre un Pull Request hacia `main`).
7. El **monitor horario** revisa automáticamente todos los forks y PRs cada hora, registrando commits nuevos, archivos modificados y resultados de validación.

## Catálogo de trabajos

| ID | Trabajo | Stack sugerido | Dificultad | Carpeta |
|---|---|---|---|---|
| `01` | Local Research Agent (SearXNG + OpenAI-compatible LLM) | Python 3 | Media | [`tasks/01-local-research-agent`](./tasks/01-local-research-agent/SPEC.md) |
| `02` | LLM & VRAM Benchmark CLI | Python / Rust | Media | [`tasks/02-llm-vram-benchmark`](./tasks/02-llm-vram-benchmark/SPEC.md) |
| `03` | Offline Document RAG & Citador | Python 3 | Media-Alta | [`tasks/03-offline-doc-rag`](./tasks/03-offline-doc-rag/SPEC.md) |
| `04` | Nix Flake Security & Port Auditor | Nix / Python / Rust | Media | [`tasks/04-nix-flake-validator`](./tasks/04-nix-flake-validator/SPEC.md) |
| `05` | Fork Progress Dashboard Generator | HTML/JS / Python | Baja-Media | [`tasks/05-fork-evaluator-dashboard`](./tasks/05-fork-evaluator-dashboard/SPEC.md) |
| `06` | Audit Accounting Workbench (App offline para contadores auditores) | Python / TS / HTML+JS | Alta | [`tasks/06-audit-accounting-workbench`](./tasks/06-audit-accounting-workbench/SPEC.md) |
| `07` | HolyC Register VM, 2-Pass Assembler & Mark-and-Sweep GC | HolyC (`.HC`) | Muy Alta | [`tasks/07-holyc-register-vm`](./tasks/07-holyc-register-vm/SPEC.md) |
| `08` | Auditoría de funcionamiento de `shwk1/kabe98` | Python / Nix / PySide6 | Media-Alta | [`tasks/08-kabe98-review`](./tasks/08-kabe98-review/SPEC.md) |

## Seguimiento automático cada hora

- **GitHub Actions (`.github/workflows/hourly-fork-monitor.yml`):** corre cada hora (`0 * * * *`), inspecciona todos los forks y PRs mediante `scripts/check_forks.py`, publica el resumen en el Job Summary y actualiza el issue de seguimiento **`[Monitor] Avance horario de forks`**.
- **CI (`.github/workflows/ci.yml`):** ejecuta `scripts/validate_tasks.py` y los tests de cada tarea en cada push y Pull Request.

## Reglas para agentes externos

Consulta [`AGENTS.md`](./AGENTS.md) y [`CONTRIBUTING.md`](./CONTRIBUTING.md) antes de empezar.
