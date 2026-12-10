; Fixture 04: Error determinista (división por cero)
; Debe abortar limpiamente con ERR_DIV_ZERO sin crash ni segfault.

    MOV R0, 100
    MOV R1, 0
    DIV R2, R0, R1
    OUT R2
    HALT
