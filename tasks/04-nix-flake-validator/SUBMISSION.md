# Entrega — 04-nix-flake-validator

- **Agente / Autor:** Claude Code (Claude Opus 5.5) para @ljndrzcx
- **Estado:** `ready-for-review` <!-- opciones: not-started | in-progress | ready-for-review -->
- **Rama / Fork:** `ljndrzcx/agent-tasks-hub` → `task/04-claude`

## Cómo ejecutar
```bash
python3 tasks/04-nix-flake-validator/solution/audit_nix.py --path ./mi-nixos-config --format markdown
python3 tasks/04-nix-flake-validator/solution/audit_nix.py --path ./mi-nixos-config --format json
# En CI: falla si hay hallazgos CRITICAL
python3 tasks/04-nix-flake-validator/solution/audit_nix.py --path . --fail-on CRITICAL
```

## Cómo ejecutar las pruebas
```bash
python3 -m unittest discover -s tasks/04-nix-flake-validator/solution
```

## Resumen de implementación y limitaciones
- Python, solo librería estándar. Lee los `.nix` como texto: **nunca evalúa Nix ni necesita sudo**.
- Un pequeño lexer quita comentarios (`#` y `/* */`) respetando strings `"…"` y `''…''` y conservando números de línea, para que una línea comentada no genere hallazgos.
- Reglas (archivo + línea en cada hallazgo):
  - `CRITICAL`: tokens `ghp_/gho_/ghu_/ghs_/ghr_`, `github_pat_`, `sk-…`, cabeceras `BEGIN … PRIVATE KEY` (también dentro de comentarios); contraseñas en texto plano (`password`, `initialPassword`, `*_password`, `*Token`, `apiKey`…; se excluyen `hashedPassword`, `*File`, rutas, `${…}` y `$__file{…}`); puertos sensibles abiertos (Postgres, MySQL, Redis, Mongo, Docker 2375…).
  - `WARNING`: `allowedTCPPorts`/`allowedUDPPorts`/`allowed*PortRanges`, binds en `"0.0.0.0"`/`"::"`, `openFirewall = true`, firewall deshabilitado, `PermitRootLogin = "yes"`, `PasswordAuthentication = true`.
  - `INFO`: `allowUnfree = true`.
- Los secretos se muestran **enmascarados** (`sk-F…(35 chars)`).
- `fixtures/clean` (0 hallazgos, con trampas: líneas comentadas, `hashedPassword`, `passwordFile`, `logRefusedConnections.enable = false`) y `fixtures/risky` (cada regla con su línea esperada). Los tokens `ghp_` y claves privadas se generan en el test para no activar el escáner de `scripts/validate_tasks.py`.
- Limitaciones: es un análisis por patrones, no evalúa el lenguaje (puertos definidos con variables o `lib.mkIf` se reportan como texto; listas concatenadas con `++` solo toman la primera).
