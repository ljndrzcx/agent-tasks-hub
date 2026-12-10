# Trabajo 06 — Audit Accounting Workbench (App completa offline para contadores auditores)

## Objetivo
Construir una aplicación completa **100% offline** (motor determinista + interfaz web local sin CDNs ni envíos a la nube) diseñada para **contadores auditores** bajo enfoque general internacional (IFRS/NIIF, moneda y formato numérico configurables).

La app debe permitir auditar libros diarios, generar el balance de comprobación, ejecutar conciliaciones bancarias automáticas, correr pruebas sustantivas de detección de anomalías y exportar papeles de trabajo auditables.

## Ubicación de entrega
- Código fuente: `tasks/06-audit-accounting-workbench/solution/`
- Documentación de entrega: `tasks/06-audit-accounting-workbench/SUBMISSION.md`
- Datos de ejemplo incluidos para desarrollo y pruebas: `tasks/06-audit-accounting-workbench/fixtures/`

## Requisitos técnicos y funcionales

### 1. Precisión decimal exacta (requisito crítico)
- Prohibido acumular errores de punto flotante (`float` binario) en cálculos monetarios.
- Todos los importes deben procesarse con aritmética decimal exacta (`Decimal` en Python, enteros en unidades mínimas/centavos en JS/Rust, etc.) y soportar moneda y separadores configurables.

### 2. Validación de Libro Diario y Balance de Comprobación
- Ingesta de Libro Diario desde CSV o JSON con columnas estándar:
  `entry_id,date,account_code,account_name,description,debit,credit,reference`
- Validaciones obligatorias:
  - **Partida doble:** verificar `sum(debit) == sum(credit)` por cada `entry_id` y a nivel global; reportar asientos descuadrados con su diferencia exacta.
  - **Correlatividad:** detectar huecos o saltos en la numeración secuencial de `entry_id`.
  - **Integridad:** detectar fechas inválidas, líneas con débito y crédito simultáneos, importes negativos o cuentas vacías.
- Generación automática del **Balance de Comprobación (Trial Balance)** agrupado por `account_code` con total débito, total crédito, saldo deudor y saldo acreedor.

### 3. Conciliación Bancaria automática (Libro Banco vs. Extracto Bancario)
- Ingesta de extracto bancario CSV (`tx_id,date,description,amount,reference`).
- Motor de emparejamiento (matching) que soporte:
  - **Coincidencia exacta 1-a-1:** mismo importe y fecha dentro de una ventana configurable (por defecto ±3 días).
  - **Coincidencia agrupada N-a-1 (subset-sum acotado):** detectar cuando 2 a 4 movimientos del libro suman exactamente un movimiento del extracto bancario dentro de la ventana de fechas (o viceversa).
- Reporte de partidas en conciliación clasificadas en:
  - Conciliadas (1-a-1 y N-a-1)
  - Pendientes en libro (ej. cheques en tránsito / depósitos no acreditados)
  - Pendientes en banco (ej. comisiones o cargos bancarios no contabilizados)

### 4. Pruebas sustantivas y detección de anomalías
- **Ley de Benford (primer dígito `1..9`):** calcular distribución observada vs. teórica ($\log_{10}(1 + 1/d)$), desviación absoluta media (MAD) y alerta de conformidad.
- **Pagos o asientos duplicados:** detectar posibles duplicados (mismo monto + misma cuenta + fecha dentro de ventana configurable).
- **Asientos en días inhábiles:** marcar asientos registrados en sábado o domingo.
- **Umbral de autorización (split/threshold testing):** detectar movimientos justo debajo de un umbral configurable (por ejemplo, entre el 95% y 99.99% de `10000.00`).
- **Montos redondos inusuales:** señalar importes múltiplos exactos de `1000` sobre un mínimo configurable.

### 5. Interfaz web offline + Papeles de Trabajo exportables
- Interfaz web autocontenida (HTML/CSS/JS sin CDNs externos, o servidor local ligero en Python/Node) que permita:
  - Cargar CSVs propios o cargar con un clic los fixtures de prueba incluidos.
  - Visualizar KPIs de auditoría, Balance de Comprobación, Conciliación Bancaria, gráfico de Ley de Benford (SVG/Canvas) y tabla filtrable de hallazgos por severidad (`HIGH`, `MEDIUM`, `LOW`).
  - Agregar notas/estado del auditor a cada hallazgo (`open`, `explained`, `exception`).
  - Exportar un **Informe / Papel de Trabajo** completo en **JSON**, **Markdown** y **HTML imprimible** (con escapado estricto contra XSS).

## Criterios de aceptación
1. **Motor verificable por CLI / tests sin navegador:**
   - Debe poder ejecutarse el análisis completo contra `tasks/06-audit-accounting-workbench/fixtures/journal_sample.csv` y `bank_statement_sample.csv` y producir un reporte JSON determinista.
2. **Detección verificada sobre los fixtures incluidos:**
   - Detecta el asiento descuadrado (`JE-0005`), el hueco correlativo (`JE-0006` faltante), el asiento en fin de semana (`JE-0008`), el pago duplicado (`JE-0009`), el monto justo bajo el umbral de `10000` (`JE-0010`), el emparejamiento agrupado N-a-1 y las partidas pendientes de conciliación.
3. **Suite de pruebas:**
   - Pruebas unitarias en `tasks/06-audit-accounting-workbench/solution/` (si es Python, ejecutables con `python3 -m unittest discover -s tasks/06-audit-accounting-workbench/solution`) cubriendo precisión decimal, partida doble, conciliación 1-a-1 y N-a-1, Benford y prevención de XSS en exportación HTML.
4. **Privacidad y seguridad:**
   - Cero llamadas de red externas (ni CDNs, ni telemetría, ni APIs externas).
