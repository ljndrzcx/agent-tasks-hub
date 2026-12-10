# Trabajo 04 — Nix Flake Security & Port Auditor

## Objetivo
Crear una herramienta CLI (Python, Bash o Rust) que analice un repositorio de configuración **NixOS Flakes** de forma estática (sin necesidad de ejecutar `nixos-rebuild`) y reporte riesgos de seguridad y exposición de red.

## Ubicación de entrega
- Código fuente: `tasks/04-nix-flake-validator/solution/`
- Documentación de entrega: `tasks/04-nix-flake-validator/SUBMISSION.md`

## Requisitos funcionales
1. **Interfaz CLI:**
   ```bash
   python3 tasks/04-nix-flake-validator/solution/audit_nix.py \
     --path ./mi-nixos-config \
     --format markdown
   ```
   - Soporta `--format markdown` y `--format json`.
2. **Reglas mínimas de auditoría estática:**
   - Detectar puertos TCP/UDP abiertos (`allowedTCPPorts`, `allowedUDPPorts`, `allowedTCPPortRanges`).
   - Detectar posibles binds en `0.0.0.0` o `::` en servicios locales.
   - Detectar posibles secretos hardcodeados (tokens `ghp_`, `gho_`, `sk-`, `BEGIN PRIVATE KEY`, contraseñas en texto plano en `.nix`).
   - Detectar `allowUnfree = true` o `PermitRootLogin = "yes"` como hallazgos informativos/advertencia.
3. **Severidades:** clasificar cada hallazgo como `CRITICAL`, `WARNING` o `INFO`, incluyendo archivo y número de línea.

## Criterios de aceptación
- Incluye fixtures de ejemplo en `solution/fixtures/` (un archivo `.nix` limpio y uno con hallazgos simulados) y pruebas automáticas que verifican detecciones y cero falsos positivos obvios.
- Nunca ejecuta código Nix arbitrario ni requiere `sudo`.
