; Fixture 02: Recolección de basura Mark-and-Sweep con referencias cíclicas
; Crea 3 objetos en ciclo vivo (R0 -> R1 -> R2 -> R0) y 3 en ciclo muerto (R3 -> R4 -> R5 -> R3).
; Luego borra las raíces del ciclo muerto, ejecuta GC y verifica que el ciclo vivo sigue intacto.
; Resultado esperado en OUT: 111, 222, 333 (y en stats GC: objects_freed >= 3, objects_live == 3)

    ; Ciclo vivo (cada objeto tiene 2 campos: [0]=valor, [1]=siguiente)
    ALLOC R0, 2
    ALLOC R1, 2
    ALLOC R2, 2
    MOV R10, 111
    MOV R11, 222
    MOV R12, 333
    SETF R0, 0, R10
    SETF R1, 0, R11
    SETF R2, 0, R12
    SETF R0, 1, R1
    SETF R1, 1, R2
    SETF R2, 1, R0

    ; Ciclo muerto
    ALLOC R3, 2
    ALLOC R4, 2
    ALLOC R5, 2
    SETF R3, 1, R4
    SETF R4, 1, R5
    SETF R5, 1, R3

    ; Eliminar referencias raíz al ciclo muerto y dejar solo R0 como raíz del ciclo vivo
    MOV R1, 0
    MOV R2, 0
    MOV R3, 0
    MOV R4, 0
    MOV R5, 0

    ; Ejecutar GC: debe liberar los 3 nodos del ciclo muerto y conservar los 3 del ciclo vivo
    GC

    ; Recorrer ciclo vivo desde R0 y emitir sus valores
    GETF R6, R0, 0
    OUT R6
    GETF R7, R0, 1
    GETF R6, R7, 0
    OUT R6
    GETF R8, R7, 1
    GETF R6, R8, 0
    OUT R6
    HALT
