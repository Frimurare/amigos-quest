; ---------------------------------------------------------------- the lullaby, a music box: tools/lull.py. Uses the zero page of the usual player.
; hush (from the program): not zero = the box stops, everybody listens
USTEP   = 23                    ; frames of an eighth: 65 beats a minute
u_ptr   = z_lead
u_fr    = z_step                ; frames left of the eighth
u_e     = z_s16                 ; eighth in the bar 0-5
u_note  = z_lnote
u_age   = z_lage

lull_init
        lda #<u_lead
        sta u_ptr
        lda #>u_lead
        sta u_ptr+1
        lda #1
        sta u_fr
        sta z_dur
        lda #5
        sta u_e
        lda #$ff
        sta z_bar
        sta u_note
        rts

lull    inc u_age
        dec u_fr
        beq +
        jmp .run
+       lda #USTEP
        sta u_fr
        lda hush
        beq +
        rts
+       inc u_e
        lda u_e
        cmp #6
        bcc .same
        lda #0
        sta u_e
        inc z_bar
        lda z_bar
        cmp #UBARS
        bcc .same
        lda #0
        sta z_bar
.same   dec z_dur               ; --- the melody
        bne .acc
        ldy #0
-       lda (u_ptr),y
        cmp #254
        bne +
        lda #<u_lead
        sta u_ptr
        lda #>u_lead
        sta u_ptr+1
        bne -
+       sta u_note
        iny
        lda (u_ptr),y
        sta z_dur
        clc
        lda u_ptr
        adc #2
        sta u_ptr
        bcc +
        inc u_ptr+1
+       ldx u_note
        lda nlo,x
        sta $d400
        lda nhi,x
        sta $d401
        lda #$11
        sta $d404
        lda #$00                ; a plucked tooth: at once, then it rings
        sta $d405
        lda #$da
        sta $d406
        lda #0
        sta u_age
.acc    ldx z_bar               ; --- the waltz: root, fifth, third, high fifth ...
        ldy u_e
        lda u_pat,y
        clc
        adc u_root,x
        tax
        lda nlo,x
        sta $d407
        lda nhi,x
        sta $d408
        lda #$11
        sta $d40b
        lda #$00
        sta $d40c
        lda u_vol,y
        sta $d40d
        lda sfx                 ; --- the low voice, once in a bar
        bne .run
        tya
        bne .run
        ldx z_bar
        lda u_root,x
        tax
        lda nlo,x
        sta $d40e
        lda nhi,x
        sta $d40f
        lda #$11
        sta $d412
        lda #$22
        sta $d413
        lda #$8b
        sta $d414
.run    lda u_fr
        cmp #USTEP-2            ; the tooth has left the pin
        bne +
        lda #$10
        sta $d404
        sta $d40b
        lda sfx
        bne .rr
        lda #$10
        sta $d412
.rr     rts
+       cmp #3                  ; two frames before the next note: all quiet, so that it starts in time
        bcs .rr
        lda #0
        sta $d40c
        sta $d40d
        lda z_dur
        cmp #1
        bne +
        lda #0
        sta $d405
        sta $d406
+       rts
u_pat   !byte 12,19,28,31,28,19
u_vol   !byte $7a,$5a,$5a,$4a,$4a,$4a
