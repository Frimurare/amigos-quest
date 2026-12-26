; ---------------------------------------------------------------- Pixel Breeze, the ending. breeze_init, then breeze once a frame.
; voice 3 plays snare and hat, and what else is struck in the recording.
; a waltz: the length of every half pulse is in p_dur (it swings, and slows down at the end). Voice 1 the melody, 2 the bass, 3 a musical box that breaks the chords
pz_p    = $50                   ; position in the tables, 2
pz_t    = $52                   ; frames left of the half pulse
pz_s    = $54                   ; half pulse in the bar, 0-5
pz_age  = $55
pz_note = $56
pz_bar  = $57
pz_pw   = $58
pz_ptr  = $5a                   ; 2
pz_dr   = $5c                   ; drum 1-3, 0 none
pz_dage = $5d                   ; frames since it began
pz_box  = $5e                   ; note of voice 3
pz_bn   = $5f                   ; note of the bass

breeze_init
        ldx #$18
        lda #0
-       sta $d400,x
        dex
        bpl -
        ldx #$0f
-       sta pz_p,x
        dex
        bpl -
        lda #15
        sta $d418
        ldx #255
        stx pz_p
        stx pz_p+1
        stx pz_note
        stx pz_bar
        lda #5
        sta pz_s
        lda #1
        sta pz_t
        rts

pz_get  sta pz_ptr              ; a/x = table, y = 0 now, 1 the next -> a
        txa
        clc
        adc pz_p+1
        sta pz_ptr+1
        tya
        clc
        adc pz_p
        tay
        bcc +
        inc pz_ptr+1
+       lda (pz_ptr),y
        rts

breeze  inc pz_age
        dec pz_t
        beq +
        jmp .run
+       inc pz_p
        bne +
        inc pz_p+1
+       ldx pz_s
        inx
        cpx #6
        bcc +
        inc pz_bar
        lda pz_bar
        cmp #PBARS
        bcc ++
        lda #0                  ; from the start
        sta pz_bar
        sta pz_p
        sta pz_p+1
++      ldx #0
+       stx pz_s
        ldy #0
        lda #<p_dur
        ldx #>p_dur
        jsr pz_get
        sta pz_t
        ldy #0
        sty pz_dage
        lda #<p_drum
        ldx #>p_drum
        jsr pz_get
        sta pz_dr
        ldy #0
        lda #<p_lead
        ldx #>p_lead
        jsr pz_get
        beq .bass
        cmp #255
        bne +
        lda #$40
        sta $d404
        bne .bass
+       sta pz_note
        tax
        lda p_lo,x
        sta $d400
        lda p_hi,x
        sta $d401
        lda #0
        sta pz_age
        lda #$41
        sta $d404
        lda #$19
        sta $d405
        lda #$8a
        sta $d406
.bass   ldy #0
        lda #<p_bass
        ldx #>p_bass
        jsr pz_get
        beq .box
        cmp #255
        bne +
        lda #$40
        sta $d40b
        bne .box
+       tax
        stx pz_bn
        lda p_lo,x
        sta $d407
        lda p_hi,x
        sta $d408
        lda #$08
        sta $d40a
        lda #$41
        sta $d40b
        lda #$09
        sta $d40c
        lda #$98
        sta $d40d
.box    ldy #0                  ; the second voice of the recording, else a note of the chord
        lda #<p_box
        ldx #>p_box
        jsr pz_get
        tax
        bne .play
        ldx pz_bar
        ldy p_ch,x
        ldx pz_s
        lda .which,x
        beq .n0
        cmp #1
        beq .n1
        ldx p_n2,y
        bne .play
.n1     ldx p_n1,y
        bne .play
.n0     ldx p_n0,y
.play   stx pz_box

.run    inc pz_pw               ; the melody breathes: slow pulse width, late vibrato
        lda pz_pw
        bpl +
        eor #$ff
+       lsr
        lsr
        lsr
        lsr
        clc
        adc #4
        sta $d403
        lda pz_t
        cmp #3
        bcs .vib
        lda #0                  ; two frames of silence before every new note: the envelope starts at once
        sta $d413
        sta $d414
        lda #$40
        sta $d412
        ldy #1
        lda #<p_lead
        ldx #>p_lead
        jsr pz_get
        beq +
        lda #0
        sta $d405
        sta $d406
        lda #$40
        sta $d404
+       ldy #1
        lda #<p_bass
        ldx #>p_bass
        jsr pz_get
        beq +
        lda #0
        sta $d40c
        sta $d40d
        lda #$40
        sta $d40b
+       rts
.vib    ldx pz_dage             ; the kick is the first two frames of the bass note, so nothing comes late
        inc pz_dage
        lda pz_dr
        cmp #1
        bne .dr3
        cpx #2
        bcc .kick
        bne .dr3
        ldy pz_bn
        lda p_lo,y
        sta $d407
        lda p_hi,y
        sta $d408
        lda #$41
        sta $d40b
        bne .dr3
.kick   lda k_wave,x
        sta $d40b
        lda k_freq,x
        sta $d408
.dr3    txa                     ; voice 3: a hat is one frame before the note, a snare takes the whole half pulse
        ldx pz_dr
        cmp d_len,x
        beq .tone
        bcs .lead
        adc d_ofs,x
        tay
        lda d_wave,y
        sta $d412
        lda d_freq,y
        sta $d40f
        lda #0
        sta $d413
        lda d_sr,x
        sta $d414
        bne .lead
.tone   cpx #2
        beq .lead
        ldx pz_box
        lda p_lo,x
        sta $d40e
        lda p_hi,x
        sta $d40f
        lda #$06
        sta $d411
        lda #$09
        sta $d413
        lda #$20
        sta $d414
        lda #$41
        sta $d412
.lead   lda pz_age
        cmp #14
        bcc .r
        and #7
        tay
        ldx pz_note
        cpx #255
        beq .r
        lda p_lo,x
        clc
        adc .wave,y
        sta $d400
        lda p_hi,x
        adc #0
        sta $d401
.r      rts
;             -  kick snare hat
d_len   !byte 0, 0, 5, 1
d_ofs   !byte 0, 0, 0, 5
d_sr    !byte 0, 0,$70,$40
d_wave  !byte $41,$81,$81,$81,$80, $81
d_freq  !byte $1a,$30,$48,$38,$30, $f0
k_wave  !byte $81,$41
k_freq  !byte $30,$0c
.which  !byte 0,2,1,2,1,2
.wave   !byte 0,14,26,30,26,14,4,0
        !source "src/breeze.inc"
