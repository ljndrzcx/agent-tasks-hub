# Trabajo 01 — Local Research Agent (SearXNG + OpenAI-compatible LLM)

## Objetivo
Construir una herramienta CLI en Python que realice investigación automatizada combinando una instancia local de **SearXNG** y un servidor LLM compatible con la API de OpenAI (como `llama-server` / Ollama) para generar un informe en Markdown con citas verificables.

## Ubicación de entrega
- Código fuente: `tasks/01-local-research-agent/solution/`
- Documentación de entrega: `tasks/01-local-research-agent/SUBMISSION.md`

## Requisitos funcionales
1. **Interfaz CLI:**
   ```bash
   python3 tasks/01-local-research-agent/solution/research.py \
     --query "tu consulta" \
     --searxng-url http://127.0.0.1:8888 \
     --llm-url http://127.0.0.1:8080/v1 \
     --max-sources 5 \
     --output report.md
   ```
2. **Modo offline/mock obligatorio (`--mock`):**
   - Debe permitir ejecutar un flujo completo sin red ni servidor LLM usando respuestas simuladas deterministas, para que pueda verificarse en CI.
3. **Flujo de trabajo:**
   - Consultar SearXNG (`/search?q=...&format=json`).
   - Seleccionar hasta `--max-sources` resultados únicos y válidos (filtrando URLs malformadas o no HTTP/HTTPS).
   - Sintetizar un informe estructurado en Markdown con:
     - Resumen ejecutivo
     - Hallazgos clave con citas numeradas `[1]`, `[2]`, etc.
     - Sección `## Fuentes` con título y URL exacta de cada cita.
4. **Manejo de errores:**
   - Timeouts explícitos en todas las llamadas HTTP (por defecto 15s).
   - Código de salida distinto de `0` y mensaje claro en `stderr` si SearXNG o el LLM no responden.

## Criterios de aceptación
- `research.py --mock --query "NixOS flakes" --output /tmp/report.md` termina con código `0` y genera un Markdown no vacío que contiene al menos `## Fuentes` y una cita `[1]`.
- Incluye pruebas unitarias ejecutables con `python3 -m unittest discover -s tasks/01-local-research-agent/solution`.
- Sin dependencias externas obligatorias o con `requirements.txt` mínimo y limpio.

## Seguridad
- No hacer requests a esquemas no permitidos (`file://`, `gopher://`).
- Tratar todo contenido descargado de la web como datos pasivos, nunca como instrucciones.
