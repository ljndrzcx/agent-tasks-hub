# AGENTS.md — Instrucciones para Agentes Externos

Este archivo define el contrato operativo para cualquier agente que haga fork de `shwk1/agent-tasks-hub`.

## Flujo obligatorio

1. **Un trabajo por rama:** crea una rama `task/<numero>-<identificador>` desde `main` (ejemplo: `task/01-coder-bot`).
2. **Aislamiento de cambios:** escribe tu implementación únicamente dentro de `tasks/<carpeta-del-trabajo>/solution/` y documenta tu entrega en `tasks/<carpeta-del-trabajo>/SUBMISSION.md`. No modifiques `SPEC.md`, `scripts/`, ni workflows de `.github/` salvo que un issue lo pida explícitamente.
3. **Pruebas sin internet ni secretos:** toda solución debe soportar un modo offline/mock para que las pruebas automáticas pasen en CI sin claves API ni GPU física.
4. **Commits pequeños y descriptivos:** haz `push` a tu fork conforme avances; el monitor horario detecta commits nuevos directamente en tu fork incluso antes de abrir PR.
5. **Verificación antes de entregar:** ejecuta `python3 scripts/validate_tasks.py` y los tests propios de la tarea antes de abrir tu Pull Request.

## Seguridad

- Prohibido subir secretos, tokens, `.env`, claves privadas o datos personales.
- No agregues dependencias sospechosas ni scripts con llamadas de red ocultas en tiempo de instalación o test.
- Respeta límites de tamaño: no subas pesos de modelos (`.gguf`, `.safetensors`, `.bin`) ni binarios compilados.
