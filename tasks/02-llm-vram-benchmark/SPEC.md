# Trabajo 02 — LLM & VRAM Benchmark CLI

## Objetivo
Construir una CLI (en Python o Rust) que mida el rendimiento de un servidor LLM local compatible con OpenAI (`/v1/chat/completions`), registrando **tokens por segundo (tok/s)**, **latencia al primer token (TTFT)** y **uso pico de VRAM**, y exporte el resultado en JSON y Markdown.

## Ubicación de entrega
- Código fuente: `tasks/02-llm-vram-benchmark/solution/`
- Documentación de entrega: `tasks/02-llm-vram-benchmark/SUBMISSION.md`

## Requisitos funcionales
1. **Interfaz CLI:**
   ```bash
   python3 tasks/02-llm-vram-benchmark/solution/bench.py \
     --llm-url http://127.0.0.1:8080/v1 \
     --model local-model \
     --runs 3 \
     --json-out bench.json \
     --md-out bench.md
   ```
   *(Si se implementa en Rust, incluir instrucciones de build y un wrapper o binario documentado en `SUBMISSION.md`.)*
2. **Métricas obligatorias por corrida y agregadas (promedio y p95):**
   - `ttft_ms`: tiempo hasta el primer chunk en streaming (SSE).
   - `tokens_per_sec`: tokens generados / tiempo de generación.
   - `total_time_ms`: latencia total de la petición.
   - `vram_peak_mb`: leído vía `nvidia-smi` si está disponible, o `null` cuando no hay GPU.
3. **Modo simulado (`--mock`):**
   - Permite correr pruebas deterministas en CI sin GPU ni `llama-server`, generando JSON y tabla Markdown válidos.

## Criterios de aceptación
- El JSON generado incluye `timestamp`, `model`, `runs` (lista) y `summary` (`avg_tps`, `avg_ttft_ms`, `vram_peak_mb`).
- El Markdown generado incluye una tabla legible con las métricas por corrida y resumen final.
- Pruebas automáticas pasan sin internet ni GPU.
