; ---------------------------------------------------------------- Bark Bit Blues, title tune. blues_init, then blues once a frame.
; swung half beats of 10, 5, 11, 5 frames = 194 beats a minute
BBARS   = 72
bz_p    = $50                   ; position in the tables, 2
bz_t    = $52                   ; frames left of the half beat
bz_n    = $53                   ; number of the half beat, low bits
bz_age  = $54                   ; lead: frames since the note began
bz_note = $55
bz_bnote= $56
bz_dr   = $57
bz_dage = $58
bz_arp  = $59
bz_c    = $5a                   ; chord, 3
bz_pw   = $5d
bz_ptr  = $5e                   ; 2
bz_stab = $60

blues_init
        ldx #$18
        lda #0
-       sta $d400,x
        dex
        bpl -
        ldx #$10
-       sta bz_p,x
        dex
        bpl -
        lda #15
        sta $d418
        lda #$ff
        sta bz_p
        sta bz_p+1
        sta bz_n
        sta bz_note
        sta bz_bnote
        lda #1
        sta bz_t
        rts

bz_get  ; a/x = table -> a = its byte at the position (carry set: the next one)
        sta bz_ptr
        txa
        clc
        adc bz_p+1
        sta bz_ptr+1
        ldy bz_p
        lda (bz_ptr),y
        rts
bz_nxt  sta bz_ptr              ; the same, one half beat ahead
        txa
        clc
        adc bz_p+1
        sta bz_ptr+1
        ldy bz_p
        iny
        bne +
        inc bz_ptr+1
+       lda (bz_ptr),y
        rts

blues   inc bz_age
        inc bz_dage
        dec bz_t
        beq +
        jmp .run
+       inc bz_n
        lda bz_n
        and #3
        tax
        lda swing,x
        sta bz_t
        inc bz_p
        bne +
        inc bz_p+1
+       lda bz_p                ; at the end back to bar 8
        cmp #<(BBARS*8)
        bne +
        lda bz_p+1
        cmp #>(BBARS*8)
        bne +
        lda #64
        sta bz_p
        lda #0
        sta bz_p+1
+       ; chord of this half bar
        lda bz_p+1
        lsr
        sta tmpb
        lda bz_p
        ror
        lsr tmpb
        ror
        tax
        ldy b_ch,x
        lda b_n0,y
        sta bz_c
        lda b_n1,y
        sta bz_c+1
        lda b_n2,y
        sta bz_c+2
        ; lead
        lda #<b_lead
        ldx #>b_lead
        jsr bz_get
        beq .bass
        cmp #255
        bne +
        lda #$40
        sta $d404
        lda #255
        sta bz_note
        bne .bass
+       sta bz_note
        tax
        lda bnlo,x
        sta $d400
        lda bnhi,x
        sta $d401
        lda #0
        sta bz_age
        lda #$41
        sta $d404
        lda #$08
        sta $d405
        lda #$98
        sta $d406
.bass   lda #<b_bass
        ldx #>b_bass
        jsr bz_get
        beq .drum
        cmp #255
        bne +
        lda #$40
        sta $d40b
        bne .drum
+       tax
        lda bnlo,x
        sta $d407
        lda bnhi,x
        sta $d408
        lda #$08
        sta $d40a
        lda #$41
        sta $d40b
        lda #$09
        sta $d40c
        lda #$77
        sta $d40d
.drum   lda #<b_drum
        ldx #>b_drum
        jsr bz_get
        sta bz_dr
        lda #0
        sta bz_dage
        sta bz_stab
        lda bz_n                ; the piano answers on the second and fourth beat
        and #3
        cmp #2
        bne .run
        inc bz_stab

.run    ; lead: moving pulse, vibrato on long notes, hard restart
        inc bz_pw
        lda bz_pw
        asl
        bcc +
        eor #$ff
+       lsr
        lsr
        lsr
        lsr
        clc
        adc #3
        sta $d403
        lda bz_t
        cmp #3
        bcs .vib
        lda #<b_lead
        ldx #>b_lead
        jsr bz_nxt
        beq .vib
        lda #0
        sta $d405
        sta $d406
        lda #$40
        sta $d404
        bne .bgate
.vib    ldx bz_note
        cpx #255
        beq .bgate
        lda bz_age
        cmp #11
        bcc .bgate
        and #7
        tay
        lda bnlo,x
        clc
        adc bvib,y
        sta $d400
        lda bnhi,x
        adc #0
        sta $d401
.bgate  lda bz_t
        cmp #3
        bcs .v3
        lda #<b_bass
        ldx #>b_bass
        jsr bz_nxt
        beq .v3
        lda #0
        sta $d40c
        sta $d40d
        lda #$40
        sta $d40b
.v3     lda bz_t
        cmp #3
        bcs .v3on
        lda #<b_drum
        ldx #>b_drum
        jsr bz_nxt
        beq .v3on
        lda #$40
        sta $d412
        lda #0
        sta $d413
        sta $d414
        rts
.v3on   lda bz_dage
        ldx bz_dr
        beq .chord
        cmp bd_len,x
        bcs .chord
        clc
        adc bd_ofs,x
        tax
        lda bd_wave,x
        sta $d412
        lda bd_freq,x
        sta $d40f
        lda #0
        sta $d413
        lda #$b0
        sta $d414
        rts
.chord  dec bz_arp
        bpl +
        lda #2
        sta bz_arp
+       ldy bz_arp
        ldx bz_c,y
        lda bnlo,x
        sta $d40e
        lda bnhi,x
        sta $d40f
        lda #0
        sta $d413
        lda bz_stab             ; loud after the hat on two and four, else soft
        beq +
        lda #$70
        bne ++
+       lda #$30
++      sta $d414
        lda #$04
        sta $d411
        lda #$41
        sta $d412
        rts
tmpb    !byte 0
swing   !byte 10,5,11,5
bvib    !byte 0,12,24,12,0,0,6,0
;             -  kick snare hat
bd_len  !byte 0, 4, 5, 2
bd_ofs  !byte 0, 0, 4, 9
bd_wave !byte $81,$41,$11,$11, $41,$81,$81,$81,$81, $81,$81
bd_freq !byte $40,$12,$09,$05, $1a,$30,$48,$38,$30, $f0,$d0
        !source "build/blues.inc"
