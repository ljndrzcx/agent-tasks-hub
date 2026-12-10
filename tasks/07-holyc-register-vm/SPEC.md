# Trabajo 07 — HolyC Register VM, 2-Pass Assembler & Mark-and-Sweep GC

## Objetivo
Implementar **íntegramente en HolyC (`.HC`)** un sistema completo de ejecución de bajo nivel compuesto por:
1. **Ensamblador de 2 pasadas** para un conjunto de instrucciones (ISA) de registros de 64 bits con etiquetas, constantes y directivas.
2. **Máquina Virtual (VM) de 16 registros (`R0`–`R15`)** con pila de llamadas, memoria lineal y heap dinámico gestionado manualmente.
3. **Recolector de Basura (GC) Mark-and-Sweep** capaz de recolectar grafos con ciclos a partir de raíces en registros y pila.
4. **Modo traza / profiler determinista** que reporte ciclos ejecutados, estado final de registros, estadísticas del GC y códigos de error sin corrupción de memoria.

> **Restricción central:** Toda la lógica del ensamblador, la VM y el GC **debe estar escrita en HolyC idiomático (`.HC`)**. No se permite implementar la lógica en Python/JS/Rust y dejar un archivo `.HC` de adorno.

## Ubicación de entrega
- Código fuente HolyC y harness de pruebas: `tasks/07-holyc-register-vm/solution/`
- Documentación de entrega: `tasks/07-holyc-register-vm/SUBMISSION.md`
- Programas de prueba incluidos: `tasks/07-holyc-register-vm/fixtures/`

## Requisitos técnicos y funcionales

### 1. HolyC idiomático obligatorio (`.HC`)
El código en `tasks/07-holyc-register-vm/solution/` debe usar constructos propios de HolyC:
- Tipos nativos de HolyC: `U0`, `I64`, `U64`, `U8`, `Bool` (y `F64` si aplica).
- Estructuras con `class` (por ejemplo `class CVM`, `class CHeapObj`, `class CLabel`, `class CInstr`).
- Gestión manual de memoria con `MAlloc` / `CAlloc` / `Free` y `MemSet` / `MemCpy`.
- Idiomatismos de HolyC donde correspondan: expresiones de rango encadenado (`0 <= reg < 16`), `switch` con rangos (`case OP_ADD...OP_MOD:`), y salida formateada estilo `Print(...)` / strings implícitos.
- Código modular separado en archivos `.HC` claros (por ejemplo `isa.HC`, `asm.HC`, `gc.HC`, `vm.HC`, `main.HC`).

### 2. Especificación del ISA y Ensamblador de 2 pasadas
El ensamblador debe parsear archivos `.asm` (comentarios con `;`, etiquetas `nombre:`, instrucciones insensibles a mayúsculas/minúsculas) en **2 pasadas** (soporte obligatorio para saltos hacia adelante *forward references*):

- **Registros:** `R0` a `R15` (enteros con signo de 64 bits `I64`).
- **Movimiento y aritmética:**
  - `MOV Rd, Rs` / `MOV Rd, imm`
  - `ADD Rd, Ra, Rb` / `SUB Rd, Ra, Rb` / `MUL Rd, Ra, Rb` / `DIV Rd, Ra, Rb` / `MOD Rd, Ra, Rb`
  - `CMP Ra, Rb` (actualiza flags `EQ`, `LT`, `GT`)
- **Control de flujo y subrutinas:**
  - `JMP label`, `JEQ label`, `JNE label`, `JLT label`, `JGT label`, `JLE label`, `JGE label`
  - `CALL label`, `RET`
  - `HALT`
- **Pila:**
  - `PUSH Rs`, `POP Rd`
- **Heap y objetos (para el GC):**
  - `ALLOC Rd, n_fields` — reserva un objeto en el heap con `n_fields` ranuras (inicializadas en `0`) y guarda su *handle*/puntero etiquetado en `Rd`.
  - `SETF Robj, idx, Rval` — escribe `Rval` en el campo `idx` (inmediato o registro) del objeto `Robj` (puede ser un entero o referencia a otro objeto).
  - `GETF Rd, Robj, idx` — lee el campo `idx` (inmediato o registro) del objeto `Robj` en `Rd`.
  - `GC` — fuerza un ciclo completo de recolección Mark-and-Sweep.
- **Salida determinista:**
  - `OUT Rs` — imprime el valor entero de `Rs` en una línea de salida estándar del programa.

### 3. Recolector de Basura Mark-and-Sweep
- Debe mantener una lista/tabla de todos los objetos vivos asignados en el heap.
- **Fase Mark:** recorre todas las raíces activas (registros `R0..R15` + elementos activos en el stack de datos) y marca recursiva o iterativamente todos los objetos alcanzables a través de sus campos, **manejando ciclos sin bucles infinitos**.
- **Fase Sweep:** libera con `Free` los objetos no marcados, desmarca los sobrevivientes y actualiza contadores (`gc_runs`, `objects_allocated`, `objects_freed`, `objects_live`).
- También debe dispararse automáticamente si se alcanza un umbral configurable de objetos vivos (por ejemplo `gc_threshold`).

### 4. Seguridad de ejecución y manejo de errores determinista
La VM nunca debe colgarse ni hacer *segfault* ante programas maliciosos o inválidos:
- **Límite de instrucciones (`max_steps`):** abortar con error `ERR_STEP_LIMIT` si un programa entra en bucle infinito.
- **División/módulo por cero:** abortar con `ERR_DIV_ZERO`.
- **Stack overflow / underflow:** abortar con `ERR_STACK_OVERFLOW` / `ERR_STACK_UNDERFLOW`.
- **Acceso fuera de rango en objeto o handle inválido:** abortar con `ERR_INVALID_HEAP_ACCESS`.
- **Etiqueta indefinida o sintaxis inválida en ensamblador:** reportar error con número de línea (`ERR_ASM_SYNTAX` / `ERR_UNDEF_LABEL`).

### 5. Ejecución verificable en Linux CI (sin TempleOS ni internet)
Dado que CI corre en Linux sin TempleOS nativo, la entrega debe poder compilarse y ejecutarse **de verdad** en Linux offline:
- Si `hcc` (HolyC Compiler) está instalado en `PATH`, debe poder compilar y ejecutar directamente.
- Como fallback obligatorio para CI estándar (Ubuntu con `gcc`/`cc` y `python3`), incluir un **adaptador/transpilador mínimo de HolyC a C** (o cabecera de compatibilidad + preprocesador documentado en `solution/`) que traduzca únicamente los constructos HolyC reales de tus `.HC`, compile el binario nativo con `gcc`/`cc` y ejecute las pruebas reales contra los fixtures.
- El código `.HC` debe permanecer válido como HolyC (no escribir C estándar con extensión `.HC`).

## Criterios de aceptación
1. **Fixtures verificados:**
   - `01_fib_iter.asm`: calcula `fib(20) = 6765` usando `CALL`/`RET` y emite `6765` vía `OUT`.
   - `02_gc_cycles.asm`: crea un ciclo de 3 objetos alcanzables y otro ciclo de 3 objetos inalcanzables, ejecuta `GC`, y verifica que exactamente los 3 inalcanzables son liberados (`objects_freed >= 3`, `objects_live == 3`) mientras el ciclo vivo sigue intacto.
   - `03_sort_array.asm`: ordena `[42, 7, 19, 3, 25, 11]` en un objeto de 6 campos en heap y emite `3, 7, 11, 19, 25, 42` en orden.
   - `04_error_cases.asm`: programa con división por cero que termina limpiamente con `ERR_DIV_ZERO` sin crash.
2. **Suite de pruebas automática:**
   - Tests en `tasks/07-holyc-register-vm/solution/test_*.py` ejecutables con `python3 -m unittest discover -s tasks/07-holyc-register-vm/solution` que:
     - Verifiquen la presencia y sintaxis HolyC auténtica en los archivos `.HC`.
     - Compilen y ejecuten el binario real generado desde los `.HC` contra todos los fixtures y casos borde (etiqueta indefinida, límite de pasos, stack underflow, acceso fuera de rango en heap).
3. **Cero red y cero binarios subidos:**
   - No subir binarios compilados al repositorio; los tests compilan en un directorio temporal (`tempfile.TemporaryDirectory()`).
