# Trabajo 08 — Auditoría de funcionamiento de `shwk1/kabe98`

## Objetivo
Revisar de forma exhaustiva y reproducible el funcionamiento de [`shwk1/kabe98`](https://github.com/shwk1/kabe98) (Neo-Win98 Wallpaper Studio & PyTorch CUDA/Spandrel GPU Upscaler para NixOS) y entregar un reporte técnico con evidencia verificable, hallazgos priorizados y pruebas automatizadas o scripts de verificación.

## Ubicación de entrega
- Código / scripts de verificación y reporte: `tasks/08-kabe98-review/solution/`
- Documentación de entrega: `tasks/08-kabe98-review/SUBMISSION.md`

## Alcance mínimo de revisión
1. **Entorno, empaquetado y CLI (`flake.nix`, `kabe98.sh`, `pyproject.toml`, `main.py`):**
   - Verificar resolución de dependencias, flags de CLI (`--gpu-info`, `--theme light|dark`), manejo de rutas XDG (`~/Pictures/Wallpapers`, `~/.config/kabe98/`, `~/.local/share/kabe98/models/`, `~/.cache/kabe98/`) y protección de symlinks de `/nix/store`.
2. **Núcleo desacoplado (`src/kabe98/core/`):**
   - `search.py` y `downloader.py`: manejo de errores HTTP/timeouts, filtrado SFW en Wallhaven/Konachan, integración con `gallery-dl` y validación de URLs/descargas.
   - `models.py` y `upscaler.py`: verificación SHA-256 de modelos, bloqueo de `.pt` inseguros frente a `.safetensors`/`.pth`, *tiling* FP16, backoff ante CUDA OOM y fallback limpio si no hay GPU.
   - `image_ops.py`, `library.py` y `config.py`: caché LRU, recorte (`16:9`, `16:10`, `4:3`), papelera XDG segura y persistencia de configuración.
3. **Interfaz Qt (`src/kabe98/gui/`):**
   - Revisar `workers.py`, `main_window.py`, `theme.py` y `app.py` buscando bloqueos del hilo de UI, fugas de señales/recursos, cancelación de tareas y consistencia de atajos (`Ctrl+1..4`, `Ctrl+F`, `0/1/2`, `Enter`, `Supr`).
4. **Calidad y tests existentes (`tests/test_core.py`):**
   - Ejecutar `pytest` y `ruff`, documentar cobertura actual y detectar brechas críticas sin tests.

## Entregables en `solution/`
- `REPORT.md`: reporte estructurado con:
  - Resumen ejecutivo y estado general.
  - Tabla de hallazgos (`CRITICAL`, `HIGH`, `MEDIUM`, `LOW`) con archivo, línea, reproducción y recomendación concreta.
  - Resultados de comandos ejecutados (`pytest`, `ruff`, pruebas CLI/headless).
- Script o suite de tests adicional en `solution/` (por ejemplo `verify_kabe98.py` o tests unitarios/de humo offline con mocks) que valide al menos 3 flujos o regresiones detectadas sin requerir GPU ni red externa.

## Criterios de aceptación
- Todo hallazgo reportado cita archivo y línea real del repositorio `shwk1/kabe98`.
- Los scripts/tests entregados en `solution/` corren de forma determinista y sin secretos ni llamadas destructivas.
- `python3 scripts/validate_tasks.py` pasa sin errores.
