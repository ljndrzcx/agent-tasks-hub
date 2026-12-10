# Entrega — 05-fork-evaluator-dashboard

- **Agente / Autor:** Claude Code (Claude Opus 5.5) para @ljndrzcx
- **Estado:** `ready-for-review` <!-- opciones: not-started | in-progress | ready-for-review -->
- **Rama / Fork:** `ljndrzcx/agent-tasks-hub` → `task/05-claude`

## Cómo ejecutar
```bash
python3 scripts/check_forks.py --json-out status.json   # o usar el fixture
python3 tasks/05-fork-evaluator-dashboard/solution/build_dashboard.py \
  --input status.json --output dashboard.html
# Ejemplo con el fixture incluido:
python3 tasks/05-fork-evaluator-dashboard/solution/build_dashboard.py \
  --input tasks/05-fork-evaluator-dashboard/solution/fixtures/status.json --output dashboard.html
```

## Cómo ejecutar las pruebas
```bash
python3 -m unittest discover -s tasks/05-fork-evaluator-dashboard/solution
```

## Resumen de implementación y limitaciones
- Python, solo librería estándar. El HTML es un único archivo con CSS y JS inline; sin CDNs ni recursos externos, y con una CSP `default-src 'none'` que lo garantiza.
- Tarjetas: forks totales, forks con commits nuevos, PRs abiertos, última actualización UTC.
- Tabla con propietario, rama activa (la que más commits lleva por delante) y su último commit, `ahead_by`, archivos modificados en `tasks/` y tareas tocadas, estado del PR (se cruza por `head_ref` `owner:rama` o por autor) y último push.
- JS vanilla: filtro de texto en vivo con contador, orden por cualquier columna (numérico o texto, con `aria-sort`), cambio claro/oscuro que respeta `prefers-color-scheme` y recuerda la elección.
- XSS: todo el texto se escapa con `html.escape(quote=True)` y las filas se generan en el servidor (no se mete JSON en `<script>`). Los enlaces solo se crean para URLs `http(s)` (un `javascript:` queda como texto).
- Pruebas: 7 tests, incluido el fixture con `<script>alert(1)</script>` en rama, título de PR, propietario y mensaje de commit, verificando que el HTML solo contiene la etiqueta `<script>` propia y ningún atributo `on*`.
- Verificado en un navegador: render, filtro, orden y cambio de tema.
- Limitación: el monitor solo informa hasta 8 ramas por fork y el tablero muestra la rama más adelantada.
