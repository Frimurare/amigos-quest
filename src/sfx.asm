; ---------------------------------------------------------------- sound effects, voice 3
startsfx
        php
        sei
        sta sfx
        sty tmp2
        tay
        lda s_len-1,y
        sta sfxt
        lda #0
        sta $d412
        lda s_ad-1,y
        sta $d413
        lda s_sr-1,y
        sta $d414
        lda #8
        sta $d411
        lda s_f-1,y
        sta $d40f
        lda s_wave-1,y
        sta $d412
        ldy tmp2
        plp
        rts
sound   ldy sfx
        beq +
        ldx s_tab-1,y           ; drawn frame by frame? tools/sfx.py
        beq .calc
        txa
        clc
        adc s_len-1,y
        sec
        sbc sfxt
        tax
        lda fx_hi-1,x
        sta $d40f
        lda fx_lo-1,x
        sta $d40e
        lda fx_w-1,x
        sta $d412
        jmp .hold
.calc
        cpy #11
        bne ++
        lda sfxt                ; miaaauu
        lsr
        lsr
        tax
        lda m_hi,x
        sta $d40f
        jmp .hold
++      cpy #6
        bne .plain
        lda sfxt                ; the fart flutters
        and #7
        tax
        lda f_hi,x
        sta $d40f
        lda f_lo,x
        sta $d40e
        jmp .hold
.plain
        lda sfxt
        and #1
        bne .hold
        ldx s_f-1,y
        clc
        lda s_now
        adc s_step-1,y
        sta s_now
        clc
        adc s_f-1,y
        sta $d40f
.hold   dec sfxt
        bne +
        lda s_wave-1,y
        and #$fe
        sta $d412
        lda #0
        sta sfx
        sta s_now
+       rts
s_now   !byte 0
;             bark jump take hurt snore fart splash stroke buzz rumble meow caw bubbles fart swim. 6 = the engine of the snowblower now
s_len   !byte FX1L, 12, 14, 24, 28, 34, 16, 8, 44, 14, 47, 22, FX13L, FX14L, FX15L
s_f     !byte 14, 12, 40, 22, 3, 4, 34, 6, 9, 5, 24, 15, 8, 6, 4
s_step  !byte -2, 3, 6, -1, 0, 0, -3, 2, 0, 1, 0, -1, 0, 0, 0
s_wave  !byte $21, $11, $41, $21, $81, $21, $81, $11, $21, $81, $21, $21, $11, $21, $81
s_ad    !byte $00, $02, $02, $04, $aa, $02, $04, $02, $44, $02, $44, $22, $00, $00, $26
s_sr    !byte $f5, $a4, $a6, $a6, $18, $f6, $87, $84, $88, $a6, $a8, $a7, $f0, $f4, $06
s_tab   !byte FX1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, FX13, FX14, FX15
m_hi    !byte 19,22,25,28,32,35,38,40,40,36,30,24
f_hi    !byte 2,4,2,3,5,2,3,1
f_lo    !byte $40,$10,$c0,$80,$20,$90,$00,$f0
        !source "build/sfx.inc"
