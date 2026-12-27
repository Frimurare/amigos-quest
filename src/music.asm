; ---------------------------------------------------------------- music player, called by the raster interrupt
STEPLEN = 5
z_lead  = $34                   ; pointer
z_step  = $36                   ; frames left of the step
z_s16   = $37                   ; step in the bar 0-15
z_bar   = $38
z_dur   = $39                   ; steps left of the lead note
z_lnote = $3a
z_lage  = $3b                   ; frames since the note began
z_pw    = $3c
z_v3    = $3d                   ; drum on voice 3
z_v3age = $3e
z_arp   = $3f
z_root  = $40
z_c     = $41                   ; three chord notes

music_init
        lda lv_kind             ; the backyard has its own tune
        cmp #4
        bcc +
        jmp OVL+15
+
minit2  lda #<m_lead            ; the usual tune, also for the laundry room
        sta z_lead
        lda #>m_lead
        sta z_lead+1
        lda #1
        sta z_step
        sta z_dur
        lda #15
        sta z_s16
        lda #$ff
        sta z_bar
        rts

music   lda lv_kind
        cmp #4
        bcc +
        jmp OVL+18
+
music2  inc z_lage
        inc z_v3age
        dec z_step
        beq .newstep
        jmp .voices
.newstep
        lda #STEPLEN
        sta z_step
        inc z_s16
        lda z_s16
        cmp #16
        bcc .samebar
        lda #0
        sta z_s16
        inc z_bar
        lda z_bar
        cmp #BARS
        bcc +
        lda #0
        sta z_bar
+       tax
        ldy m_chord,x
        lda c_root,y
        sta z_root
        lda c_n0,y
        sta z_c
        lda c_n1,y
        sta z_c+1
        lda c_n2,y
        sta z_c+2
.samebar
        dec z_dur               ; --- lead
        bne .bass
        ldy #0
.get    lda (z_lead),y
        cmp #254
        bne +
        lda #<m_lead
        sta z_lead
        lda #>m_lead
        sta z_lead+1
        bne .get
+       sta z_lnote
        iny
        lda (z_lead),y
        sta z_dur
        clc
        lda z_lead
        adc #2
        sta z_lead
        bcc +
        inc z_lead+1
+       lda #0
        sta z_lage
        ldx z_lnote
        bmi .bass
        lda nlo,x
        sta $d400
        lda nhi,x
        sta $d401
        lda #$41                ; gate first, envelope after: the other way round
        sta $d404               ; two notes out of three start 33 ms late
        lda #$08
        sta $d405
        lda #$a8
        sta $d406
.bass   ldx z_s16               ; --- bass
        ldy m_bass,x
        beq .drum
        lda z_root
        clc
        adc b_add,y
        tax
        lda nlo,x
        sta $d407
        lda nhi,x
        sta $d408
        lda #0
        sta $d409
        lda #6
        sta $d40a
        lda #$41
        sta $d40b
        lda #$07
        sta $d40c
        lda #$86
        sta $d40d
.drum   ldx z_bar               ; --- drums
        lda m_fill,x
        ora z_s16
        tax
        lda m_drum,x
        sta z_v3
        lda #0
        sta z_v3age

.voices ; lead: moving pulse width, vibrato on long notes, gate off before the next one
        inc z_pw
        lda z_pw
        asl
        bcc +
        eor #$ff
+       lsr
        lsr
        lsr
        lsr
        clc
        adc #4
        sta $d403
        lda z_pw
        asl
        asl
        asl
        asl
        sta $d402
        lda z_lnote
        bmi .leadoff
        lda z_dur
        cmp #1
        bne +
        lda z_step
        cmp #3                  ; two frames before the next note: hard restart,
        bcc .leadoff            ; else the sid's envelope starts it up to 33 ms late
+       lda z_lage
        cmp #9
        bcc .bassgate
        and #7
        tay
        ldx z_lnote
        lda nlo,x
        clc
        adc vib,y
        sta $d400
        lda nhi,x
        adc #0
        sta $d401
        jmp .bassgate
.leadoff
        lda #0
        sta $d405
        sta $d406
        lda #$40
        sta $d404
.bassgate
        lda z_step
        cmp #2
        bne +
        lda #0
        sta $d40c
        sta $d40d
        lda #$40
        sta $d40b
+       lda sfx                 ; voice 3 is lent to the sound effects
        beq .v3
        rts
.v3
        lda z_step              ; two frames before a drum: gate off, envelope 0
        cmp #3
        bcs .v3on
        ldx z_bar
        lda m_fill,x
        ora z_s16
        tax
        lda m_drum+1,x          ; after step 15 comes a kick, always
        beq .v3on
        lda #$40
        sta $d412
        lda #0
        sta $d413
        sta $d414
        rts
.v3on   lda z_v3age
        cmp #5
        bcs .chord
        ldx z_v3
        beq .chord
        cmp d_len,x
        bcs .chord
        clc
        adc d_ofs,x
        tax
        lda d_wave,x
        sta $d412
        lda d_freq,x
        sta $d40f
        lda #0
        sta $d413
        lda #$b0
        sta $d414
        rts
.chord  dec z_arp               ; chord as a fast arpeggio, soft
        bpl +
        lda #2
        sta z_arp
+       ldy z_arp
        ldx z_c,y
        lda nlo,x
        sta $d40e
        lda nhi,x
        sta $d40f
        lda #0
        sta $d413
        lda #$40                ; the envelope can only fall to this, never rise
        sta $d414
        lda #$03
        sta $d411
        lda #$41
        sta $d412
        rts
vib     !byte 0,20,40,20,0,0,10,0
;             -  kick snare hat
d_len   !byte 0, 4, 4, 1
d_ofs   !byte 0, 0, 4, 8
d_wave  !byte $81,$41,$11,$11, $41,$81,$81,$81, $81
d_freq  !byte $40,$12,$09,$05, $1a,$30,$48,$38, $f0
        !source "build/music.inc"
