; plays the night tune of the backyard only, for listening: tools/breeze/listen.sh out.wav tune3
        !to "build/tune3.prg", cbm
        * = $0801
        !byte $0c,$08,$0a,$00,$9e,$32,$30,$36,$34,$00,$00,$00
z_lead  = $34
z_step  = $36
z_s16   = $37
z_bar   = $38
z_dur   = $39
z_lnote = $3a
z_lage  = $3b
z_v3    = $3d
z_v3age = $3e
sfx     = $1a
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
        jsr night_init
loop
-       lda $d012
        cmp #250
        bne -
        jsr night
-       lda $d012
        cmp #250
        beq -
        jmp loop
        !source "src/night.asm"
        !source "build/night.inc"
        !source "build/nfreq.inc"
