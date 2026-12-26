; plays the tune of the ending only, for listening
        !to "build/tune2.prg", cbm
        * = $0801
        !byte $0c,$08,$0a,$00,$9e,$32,$30,$36,$34,$00,$00,$00
        * = $0810
        sei
        lda #0
        sta $d011
        jsr breeze_init
loop
-       lda $d012
        cmp #250
        bne -
        jsr breeze
-       lda $d012
        cmp #250
        beq -
        jmp loop
        !source "src/breeze.asm"
