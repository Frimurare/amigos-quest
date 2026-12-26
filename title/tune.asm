; plays the title tune only, for listening
        !to "build/tune.prg", cbm
        * = $0801
        !byte $0c,$08,$0a,$00,$9e,$32,$30,$36,$34,$00,$00,$00
        * = $0810
        sei
        lda #0
        sta $d011
        jsr blues_init
loop
-       lda $d012
        cmp #250
        bne -
        jsr blues
-       lda $d012
        cmp #250
        beq -
        jmp loop
        !source "src/blues.asm"
