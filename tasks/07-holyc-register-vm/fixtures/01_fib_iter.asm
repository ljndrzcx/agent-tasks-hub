; Fixture 01: Fibonacci iterativo con CALL/RET y forward reference
; Resultado esperado en OUT: 6765 (fib(20))

    MOV R0, 20
    CALL fib
    OUT R1
    HALT

fib:
    PUSH R2
    PUSH R3
    PUSH R4
    PUSH R5
    MOV R1, 0        ; a = 0
    MOV R2, 1        ; b = 1
    MOV R3, 0        ; i = 0
    MOV R5, 1        ; constante 1
fib_loop:
    CMP R3, R0
    JGE fib_done
    ADD R4, R1, R2   ; next = a + b
    MOV R1, R2       ; a = b
    MOV R2, R4       ; b = next
    ADD R3, R3, R5   ; i = i + 1
    JMP fib_loop
fib_done:
    POP R5
    POP R4
    POP R3
    POP R2
    RET
