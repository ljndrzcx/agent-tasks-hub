# Trabajo 03 — Offline Document RAG & Citador

## Objetivo
Implementar un indexador y buscador 100% offline para carpetas locales de documentación (`.md`, `.txt`, `.py`, `.nix`, `.rs`) que responda preguntas recuperando fragmentos relevantes y citando **archivo y rango exacto de líneas**.

## Ubicación de entrega
- Código fuente: `tasks/03-offline-doc-rag/solution/`
- Documentación de entrega: `tasks/03-offline-doc-rag/SUBMISSION.md`

## Requisitos funcionales
1. **Indexación:**
   ```bash
   python3 tasks/03-offline-doc-rag/solution/rag.py index \
     --source ./docs \
     --db ./index.sqlite
   ```
   - Divide archivos en chunks con solapamiento preservando `file_path`, `start_line` y `end_line`.
   - Almacena el índice en SQLite (idealmente usando FTS5 o BM25 en Python puro).
2. **Consulta:**
   ```bash
   python3 tasks/03-offline-doc-rag/solution/rag.py query \
     --db ./index.sqlite \
     --question "¿Cómo se configura el firewall?" \
     --top-k 5 \
     --format json
   ```
   - Soporta `--format markdown` y `--format json`.
   - Cada resultado incluye `file_path`, `start_line`, `end_line`, `score` y `snippet`.
   - Opcionalmente acepta `--llm-url` para sintetizar una respuesta final citando `[archivo:L10-L25]`, pero debe funcionar sin LLM en modo solo recuperación.

## Criterios de aceptación
- Indexa un directorio de prueba y responde consultas con citas de línea verificables (el texto en `start_line..end_line` coincide con el archivo original).
- Ignora directorios binarios o excluidos (`.git`, `node_modules`, `__pycache__`, `target`).
- Pruebas unitarias completas en `solution/`.
