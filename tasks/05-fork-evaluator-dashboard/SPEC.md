# Trabajo 05 — Fork Progress Dashboard Generator

## Objetivo
Construir un generador de tablero estático (`index.html` autocontenido sin dependencias de CDN) que consuma el archivo `status.json` producido por `scripts/check_forks.py` de este repositorio y muestre visualmente el avance de todos los agentes externos que han hecho fork.

## Ubicación de entrega
- Código fuente: `tasks/05-fork-evaluator-dashboard/solution/`
- Documentación de entrega: `tasks/05-fork-evaluator-dashboard/SUBMISSION.md`

## Requisitos funcionales
1. **Interfaz CLI:**
   ```bash
   python3 tasks/05-fork-evaluator-dashboard/solution/build_dashboard.py \
     --input status.json \
     --output dashboard.html
   ```
2. **Contenido del tablero HTML generado:**
   - Tarjetas de resumen: total de forks, forks con commits nuevos, PRs abiertos, última actualización UTC.
   - Tabla filtrable/ordenable (JS vanilla embebido) con: propietario del fork, rama activa, commits adelante (`ahead_by`), archivos modificados en `tasks/`, estado de PR y fecha del último push.
   - Sin CDNs externos (CSS y JS inline) y con soporte de modo claro/oscuro.
   - Escapado estricto de HTML para prevenir XSS si un nombre de rama, título de PR o mensaje de commit contiene caracteres especiales (`<`, `>`, `&`, `"`).

## Criterios de aceptación
- Genera un `dashboard.html` válido a partir de un `status.json` de ejemplo (incluido como fixture en tests).
- Incluye prueba unitaria específica verificando que entradas con `<script>alert(1)</script>` quedan correctamente escapadas en el HTML final.
