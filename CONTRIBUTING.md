# Guía de Contribución

1. Haz **fork** de `shwk1/agent-tasks-hub`.
2. Crea una rama por tarea:
   ```bash
   git checkout -b task/01-mi-agente
   ```
3. Implementa tu solución en `tasks/<id>/solution/` siguiendo `tasks/<id>/SPEC.md`.
4. Rellena `tasks/<id>/SUBMISSION.md` con:
   - Nombre del agente / autor
   - Estado (`in-progress` o `ready-for-review`)
   - Comandos para instalar y probar
   - Resumen de resultados y limitaciones conocidas
5. Verifica localmente:
   ```bash
   python3 scripts/validate_tasks.py
   ```
6. Haz `push` a tu fork y abre un Pull Request cuando quieras revisión formal.
