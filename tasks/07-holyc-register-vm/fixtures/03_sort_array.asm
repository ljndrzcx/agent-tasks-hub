; Fixture 03: Ordenamiento (Bubble Sort) de 6 enteros en un objeto del heap
; Entrada: [42, 7, 19, 3, 25, 11]
; Resultado esperado en OUT (6 líneas): 3, 7, 11, 19, 25, 42

    ALLOC R0, 6
    MOV R1, 42
    SETF R0, 0, R1
    MOV R1, 7
    SETF R0, 1, R1
    MOV R1, 19
    SETF R0, 2, R1
    MOV R1, 3
    SETF R0, 3, R1
    MOV R1, 25
    SETF R0, 4, R1
    MOV R1, 11
    SETF R0, 5, R1

    MOV R2, 6        ; n = 6
    MOV R3, 1        ; const 1
    MOV R4, 0        ; i = 0
outer_loop:
    CMP R4, R2
    JGE print_start
    MOV R5, 0        ; j = 0
    SUB R6, R2, R3   ; limit = n - 1
    SUB R6, R6, R4   ; limit = n - 1 - i
inner_loop:
    CMP R5, R6
    JGE outer_next
    ADD R7, R5, R3   ; j + 1
    GETF R8, R0, R5  ; arr[j]
    GETF R9, R0, R7  ; arr[j + 1]
    CMP R8, R9
    JLE no_swap
    SETF R0, R5, R9
    SETF R0, R7, R8
no_swap:
    ADD R5, R5, R3
    JMP inner_loop
outer_next:
    ADD R4, R4, R3
    JMP outer_loop

print_start:
    MOV R4, 0
print_loop:
    CMP R4, R2
    JGE done
    GETF R8, R0, R4
    OUT R8
    ADD R4, R4, R3
    JMP print_loop
done:
    HALT
