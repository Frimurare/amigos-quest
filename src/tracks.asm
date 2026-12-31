; ---------------------------------------------------------------- a small player for old tunes: three voices, each a list of note, length (tools/tracks.py). 254 = from the top.
; Voice 3 only when no sound needs it. The level gives t_tempo (frames of a step) and the labels tr_lo, tr_hi
k_ptr   = $34                   ; 2 for each voice
k_dur   = $3a                   ; 3
k_fr    = $3d
k_top   = $3e                   ; counts how many times it has begun
k_voi   = $3f
tr_init ldx #2
-       txa
        asl
        tay
        lda tr_lo,x
        sta k_ptr,y
        lda tr_hi,x
        sta k_ptr+1,y
        lda #1
        sta k_dur,x
        dex
        bpl -
        lda #1
        sta k_fr
        lda #0
        sta k_top
        sta $d404
        sta $d40b
        rts
tr_play dec k_fr
        beq +
        rts
+       lda t_tempo
        sta k_fr
        ldx #2
.v      stx k_voi
        dec k_dur,x
        beq .new
        lda k_dur,x             ; the last step of a note: let go
        cmp #1
        bne .nv
        ldy voff,x
        cpx #2
        bne +
        lda sfx
        bne .nv
+       lda t_wave,x
        and #$fe
        sta $d404,y
.nv     ldx k_voi
        dex
        bpl .v
        rts
.new    txa
        asl
        tax
        lda (k_ptr,x)
        cmp #254
        bne +
        txa
        lsr
        tay
        bne ++
        inc k_top
++      lda tr_lo,y
        sta k_ptr,x
        lda tr_hi,y
        sta k_ptr+1,x
        lda (k_ptr,x)
+       pha
        inc k_ptr,x
        bne +
        inc k_ptr+1,x
+       lda (k_ptr,x)
        inc k_ptr,x
        bne +
        inc k_ptr+1,x
+       ldx k_voi
        sta k_dur,x
        pla
        !ifdef TR_INS {
        cmp #253                ; another instrument: what follows is its place in the list
        bne +
        ldy k_dur,x
        lda i_ad,y
        sta t_ad,x
        lda i_sr,y
        sta t_sr,x
        lda i_wave,y
        sta t_wave,x
        lda i_pw,y
        sta t_pw,x
        jmp .new
+       cmp #255
        bne +
        jmp .nv
+
        } else {
        cmp #255
        beq .nv
        }
        cpx #2
        bne +
        ldy sfx
        bne .nv
+       ldy voff,x
        tax
        lda nlo,x
        sta $d400,y
        lda nhi,x
        sta $d401,y
        ldx k_voi
        lda #0
        sta $d404,y
        sta $d402,y
        lda t_pw,x
        sta $d403,y
        lda t_ad,x
        sta $d405,y
        lda t_sr,x
        sta $d406,y
        lda t_wave,x
        sta $d404,y
        !ifdef TR_INS {
        jmp .nv
        } else {
        bne .nv
        }
voff    !byte 0,7,14
