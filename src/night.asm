; ---------------------------------------------------------------- the night tune, tools/night.py. Uses the zero page of the usual player
NSTEP   = 22                    ; frames of an eighth note
n_ptr   = z_lead
n_fr    = z_step                ; frames left of the eighth
n_e     = z_s16                 ; eighth in the bar 0-7
n_note  = z_lnote
n_age   = z_lage
n_v3    = z_v3                  ; note of the low voice
n_v3a   = z_v3age               ; frames since it began, 255 = lost to a sound effect

night_init
        lda #<n_lead
        sta n_ptr
        lda #>n_lead
        sta n_ptr+1
        lda #1
        sta n_fr
        sta z_dur
        lda #7
        sta n_e
        lda #$ff
        sta z_bar
        sta n_note
        rts

night   inc n_age
        dec n_fr
        beq +
        jmp .run
+
!ifdef HOTTUNE {
        lda nstep               ; the hotter the faster
} else {
        lda #NSTEP
}
        sta n_fr
        inc n_e
        lda n_e
        cmp #8
        bcc .same
        lda #0
        sta n_e
        inc z_bar
        lda z_bar
        cmp #NBARS
        bcc .same
        lda #0
        sta z_bar
.same   dec z_dur               ; --- the melody: a soft pulse, comes slowly
        bne .pluck
        ldy #0
-       lda (n_ptr),y
        cmp #254
        bne +
        lda #<n_lead
        sta n_ptr
        lda #>n_lead
        sta n_ptr+1
        bne -
+       sta n_note
        iny
        lda (n_ptr),y
        sta z_dur
        clc
        lda n_ptr
        adc #2
        sta n_ptr
        bcc +
        inc n_ptr+1
+       ldx n_note
        bmi .pluck
        lda #0
        sta n_age
        lda nlo,x
        sta $d400
        lda nhi,x
        sta $d401
        lda #$11
        sta $d404
        lda #$59                ; attack 56 ms
        sta $d405
        lda #$a9
        sta $d406
.pluck  ldx z_bar               ; --- the chord, plucked
        ldy n_e
        lda n_pat,y
        cmp #255                ; the third
        bne +
        lda n_third,x
        clc
        adc #12
+       clc
        adc n_root,x
        tax
        lda nlo,x
        sta $d407
        lda nhi,x
        sta $d408
        lda #0
        sta $d409
        lda #3
        sta $d40a
        lda #$41
        sta $d40b
        lda #$0a
        sta $d40c
        lda n_vol,y
        sta $d40d
        lda sfx                 ; --- the low voice, two notes in a bar
        bne .lost
        tya
        and #3
        bne .run
        tya
        lsr
        lsr
        sta tmpn
        lda z_bar
        asl
        ora tmpn
        tax
        lda n_pad,x
        tax
        lda nlo,x
        sta $d40e
        lda nhi,x
        sta $d40f
        lda #$11
        sta $d412
        lda #$88
        sta $d413
        lda #$68
        sta $d414
        jmp .run
.lost
.run    lda n_note
        bmi .off
        lda z_dur               ; hard restart two frames before the next note
        cmp #1
        bne .vib
        lda n_fr
        cmp #3
        bcc .off
        cmp #6
        bcs .vib
        lda #$10
        sta $d404
        bne .r2
.vib    lda n_age               ; a long note begins to swing after a while
        cmp #26
        bcc .r2
        lsr
        and #7
        tay
        ldx n_note
        lda nlo,x
        clc
        adc n_vib,y
        sta $d400
        lda nhi,x
        adc #0
        sta $d401
        jmp .r2
.off    lda #0
        sta $d405
        sta $d406
        lda #$10
        sta $d404
.r2     lda n_fr
        cmp #3
        bcs .rr
        lda #0
        sta $d40c
        sta $d40d
        lda #$40
        sta $d40b
        lda sfx
        bne .rr
        lda n_e
        and #3
        cmp #3
        bne .rr
        lda #0                  ; the low voice too
        sta $d413
        sta $d414
        lda #$10
        sta $d412
.rr     rts
tmpn    !byte 0
n_pat   !byte 0,7,12,255,19,255,12,7
n_vol   !byte $49,$29,$29,$39,$29,$29,$29,$29
n_vib   !byte 0,3,6,8,6,3,0,0
