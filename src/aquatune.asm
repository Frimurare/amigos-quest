; ---------------------------------------------------------------- the music under water: tools/aquatune.py. Uses the zero page of the usual player.
; Voice 2 ripples through the chord behind a filter that opens and shuts like waves, voice 1 sings, voice 3 is the depth when no sound needs it
q_ptr   = z_lead
q_fr    = z_step
q_e     = z_s16                 ; eighth in the bar 0-7
q_note  = z_lnote
q_age   = z_lage                ; frames since the note began
q_wav   = z_arp                 ; the waves of the filter
q_first !byte 0                 ; first bar in q_bars, how many, frames of an eighth
q_n     !byte 0
q_step  !byte 0
q_cut   !byte 0

aqua_init
        lda #0
        sta $d404
        sta $d40b
        sta $d402
        sta $d415
        sta q_wav
        lda #0
        ldx #QLIGHT
        ldy #13
        sta q_cut
        lda lv_kind
        cmp #17
        lda #0
        bcc +
        lda #28                 ; the filter is darker, the tune slower
        sta q_cut
        lda #QLIGHT
        ldx #QDARK
        ldy #17
+       sta q_first
        stx q_n
        sty q_step
        jsr .first
        lda #1
        sta q_fr
        sta z_dur
        lda #7
        sta q_e
        lda #255
        sta z_bar
        sta q_note
        lda #$82                ; voice 2 through the filter
        sta $d417
        lda #$1f
        sta $d418
        rts
.first  lda q_first
        bne +
        lda #<q_light
        ldy #>q_light
        bne ++
+       lda #<q_dark
        ldy #>q_dark
++      sta q_ptr
        sty q_ptr+1
        rts

aqua    inc q_wav
        lda q_wav               ; there and back in five seconds
        bpl +
        eor #255
+       lsr
        clc
        adc #22
        sec
        sbc q_cut
        bcs +
        lda #4
+       cmp #9
        bcs +
        lda #9
+       sta $d416
        lda q_wav               ; the width of the pulse goes along
        asl
        sta $d409
        lda q_wav
        lsr
        lsr
        lsr
        lsr
        eor #15
        sta tmp_
        lda q_wav
        bmi +
        lda #15
        sec
        sbc tmp_
        sta tmp_
+       lda tmp_
        lsr
        clc
        adc #3
        sta $d40a
        inc q_age
        bne +
        dec q_age
+       dec q_fr
        beq +
        jmp .run
+       lda q_step
        sta q_fr
        inc q_e
        lda q_e
        cmp #8
        bcc .same
        lda #0
        sta q_e
        inc z_bar
        lda z_bar
        cmp q_n
        bcc .same
        lda #0
        sta z_bar
.same   dec z_dur               ; --- the song
        bne .ripple
        ldy #0
-       lda (q_ptr),y
        cmp #254
        bne +
        jsr .first
        ldy #0
        beq -
+       tax
        iny
        lda (q_ptr),y
        sta z_dur
        clc
        lda q_ptr
        adc #2
        sta q_ptr
        bcc +
        inc q_ptr+1
+       cpx #255
        beq .rest
        stx q_note
        lda #$10                ; soft: a triangle that swells and rings
        sta $d404
        lda #$79
        sta $d405
        lda #$99
        sta $d406
        lda #$11
        sta $d404
        lda #0
        sta q_age
        beq .ripple
.rest   lda #$10
        sta $d404
.ripple lda z_bar               ; --- the chord
        clc
        adc q_first
        tay
        ldx q_bars,y
        lda q_e
        and #7
        tay
        lda q_pat,y
        beq .c0
        cmp #2
        bcc .c1
        beq .c2
        lda q_c3,x
        bpl .play
.c0     lda q_c0,x
        bpl .play
.c1     lda q_c1,x
        bpl .play
.c2     lda q_c2,x
.play   tay
        lda nlo,y
        sta $d407
        lda nhi,y
        sta $d408
        lda #$40
        sta $d40b
        lda #$09
        sta $d40c
        lda #$48
        sta $d40d
        lda #$41
        sta $d40b
        lda q_e                 ; --- the depth, twice in a bar
        and #3
        bne .run
        lda sfx
        bne .run
        lda q_root,x
        tay
        lda nlo,y
        sta $d40e
        lda nhi,y
        sta $d40f
        lda #$10
        sta $d412
        lda #$5b
        sta $d413
        lda #$8a
        sta $d414
        lda #$11
        sta $d412
.run    lda q_fr
        cmp #4
        bne .vib
        lda #$40                ; let go of the ripple
        sta $d40b
        lda sfx
        bne .vib
        lda q_e
        and #3
        cmp #3
        bne .vib
        lda #$10
        sta $d412
.vib    ldx q_note              ; the song trembles when the note has lived for a while
        bmi .rr
        lda nlo,x
        ldy nhi,x
        sta tmp_
        lda q_age
        cmp #18
        bcc .flat
        lsr
        and #7
        tax
        lda tmp_
        clc
        adc q_vib,x
        sta tmp_
        bcc .flat
        iny
.flat   lda tmp_
        sta $d400
        sty $d401
.rr     rts
tmp_    !byte 0
q_pat   !byte 0,1,2,3,2,1,3,2
q_vib   !byte 0,14,24,28,24,14,0,0
