; the new sound effects alone, for listening: tools/breeze/listen.sh out.wav sfx
        !to "build/sfx.prg", cbm
        * = $0801
        !byte $0c,$08,$0a,$00,$9e,$32,$30,$36,$34,$00,$00,$00
sfx     = $1a
sfxt    = $1b
tmp2    = $08
        * = $0810
        sei
        lda #0
        sta $d011
        sta sfx
        ldx #$18
-       sta $d400,x
        dex
        bpl -
        lda #15
        sta $d418
        ldx #0
next    lda list,x
        beq done
        stx place
        jsr startsfx
        lda #60
        sta count
frame   lda $d012
        cmp #250
        bne frame
        jsr sound
-       lda $d012
        cmp #250
        beq -
        dec count
        bne frame
        ldx place
        inx
        bne next
done    jmp *
place   !byte 0
count   !byte 0
list    !byte 1,1,1,14,14,13,13,0
        !source "src/sfx.asm"
