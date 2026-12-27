; ---------------------------------------------------------------- the waltz on the moon: tools/waltz.py. Uses the zero page of the usual player. A bar is 48 frames
WSTEP   = 8                     ; frames of an eighth
w_ptr   = z_lead
w_fr    = z_step
w_e     = z_s16                 ; eighth in the bar 0-5
waltz_init
        lda #<w_lead
        sta w_ptr
        lda #>w_lead
        sta w_ptr+1
        lda #1
        sta w_fr
        sta z_dur
        lda #3                  ; begins with the upbeat
        sta w_e
        lda #WBARS-1
        sta z_bar
        lda #0
        sta $d404
        sta $d40b
        rts
waltz   dec w_fr
        beq +
        jmp .run
+       lda #WSTEP
        sta w_fr
        inc w_e
        lda w_e
        cmp #6
        bcc .same
        lda #0
        sta w_e
        inc z_bar
        lda z_bar
        cmp #WBARS
        bcc .same
        lda #0
        sta z_bar
.same   dec z_dur               ; --- the melody: a flute
        bne .acc
        ldy #0
        lda (w_ptr),y
        cmp #254
        bne +
        lda #<(w_lead+2)        ; the last note was the upbeat already
        sta w_ptr
        lda #>(w_lead+2)
        sta w_ptr+1
        lda (w_ptr),y
+       pha
        iny
        lda (w_ptr),y
        sta z_dur
        clc
        lda w_ptr
        adc #2
        sta w_ptr
        bcc +
        inc w_ptr+1
+       pla
        cmp #255
        beq .acc
        tax
        lda nlo,x
        sta $d400
        lda nhi,x
        sta $d401
        lda #$00
        sta $d404
        lda #$17
        sta $d405
        lda #$a7
        sta $d406
        lda #$11
        sta $d404
.acc    lda w_e                 ; --- hm ta ta
        lsr
        bcs .run
        tay
        ldx z_bar
        lda w_root,x
        clc
        adc w_pat,y
        tax
        lda nlo,x
        sta $d407
        lda nhi,x
        sta $d408
        lda #0
        sta $d40b
        sta $d40a
        lda #4
        sta $d40a
        lda #$08
        sta $d40c
        lda w_vol,y
        sta $d40d
        lda #$11
        sta $d40b
        tya
        bne .run
        lda sfx                 ; the bass, if no sound needs its voice
        bne .run
        ldx z_bar
        lda w_root,x
        tax
        lda nlo,x
        sta $d40e
        lda nhi,x
        sta $d40f
        lda #0
        sta $d412
        lda #$09
        sta $d413
        lda #$88
        sta $d414
        lda #$11
        sta $d412
.run    lda w_fr
        cmp #3
        bne .rr
        lda #$10                ; let go
        sta $d40b
        ldx z_dur
        dex
        bne +
        sta $d404
+       ldx sfx
        bne .rr
        sta $d412
.rr     rts
w_pat   !byte 12,16,19
w_vol   !byte $88,$57,$57
        !source "build/waltz.inc"
