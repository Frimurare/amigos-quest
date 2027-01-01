; ---------------------------------------------------------------- which tune: Amigo's Stroll (tools/stroll.py), except where the level brings its own.
; Paws in the Dark (src/paws.asm) is for the garages, the pipes, the living room, the office, the server corner and the refrigerator, Doggy Dash (src/dash.asm) is for the snow, and the robot in src/robot.asm. The Claws of Fate is for the crab
; zero page of the players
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

DASH    = $c900
P_DASH  = 2                     ; its place in the list of group 4
P_DOOM  = 10                    ; The Claws of Fate (src/doom.asm), group 3
SNOW    = 11
CRAB    = 10                    ; the level
music2  = tr_play
music_init
        lda #<tr_play
        ldx #>tr_play
        jsr setmus
        lda lv_kind
        cmp #4
        bcs .own
        ldx level
        cpx #CRAB
        bne +
        ldy #P_DOOM
        bne piniy
+       cpx #SNOW
        bne .stroll
        ldy #P_DASH
dashon  lda #>DASH              ; y = its place in the list
        jsr blob
        lda #<(DASH+3)
        ldx #>(DASH+3)
        jsr setmus
        jmp DASH
.own    lda #<(OVL+18)
        ldx #>(OVL+18)
        jsr setmus
        jmp OVL+15
.stroll lda l_grp-1,x           ; x is still the level
        cmp #GARAGE
        beq pinit
        cpx #PIPES              ; the two levels with the pipes
        bcc minit2
        cpx #CRAB
        bcs minit2
        ldy #P_SONG3
        bne piniy
minit2  lda #<s_stroll
        ldx #>s_stroll
        bne setsong
pinit   ldy #P_SONG2            ; the same place in all the groups that have it
piniy   lda #>SONG2             ; y = its place
        jsr blob
        lda #<SONG2
        ldx #>SONG2
setsong sta u_src
        stx u_src+1
        ldy #SHEAD-1
-       lda (u_src),y
        sta s_head,y
        dey
        bpl -
        jmp tr_init
SONG2   = $c900
P_SONG2 = 6
P_SONG3 = 12
PIPES   = 8
GARAGE  = 2                     ; group
s_head                          ; the song that is played: where its voices begin, tempo, instruments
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
setmus  sta music+1
        stx music+2
        rts
music   jmp tr_play
TR_INS  = 1
        !source "src/tracks.asm"
        !source "build/freq.inc"
        !source "build/stroll.inc"
