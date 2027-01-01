; plays the usual tune (or with -DPAWS=1 the one of the garages) only, for listening: tools/breeze/listen.sh out.wav tune4
        !to "build/tune4.prg", cbm
        * = $0801
        !byte $0c,$08,$0a,$00,$9e,$32,$30,$36,$34,$00,$00,$00
sfx     = $1a
TR_INS  = 1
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
        ldx #SHEAD-1
-       lda s_from,x
        sta s_head,x
        dex
        bpl -
        jsr tr_init
loop
-       lda $d012
        cmp #250
        bne -
        jsr tr_play
-       lda $d012
        cmp #250
        beq -
        jmp loop
        !source "src/tracks.asm"
        !ifdef PAWS {
        !source "build/paws.inc"
s_from  = p_song
        } else { !ifdef DOOM {
        !source "build/doom.inc"
s_from  = p_song
        } else {
        !source "build/stroll.inc"
s_from  = s_stroll
        } }
s_head
tr_lo   !fill 3
tr_hi   !fill 3
t_tempo !fill 1
i_ad    !fill 5
i_sr    !fill 5
i_wave  !fill 5
i_pw    !fill 5
SHEAD   = *-s_head
t_ad    !fill 3
t_sr    !fill 3
t_wave  !fill 3
t_pw    !fill 3
        !source "build/freq.inc"
