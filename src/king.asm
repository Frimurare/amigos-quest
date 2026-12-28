; ---------------------------------------------------------------- the hall of the Rat King, group 16, the boss. Assembled by itself for OVL ($b000).
; lv_kind 24: the king walks after Amigo, throws cheese to where he stands, and later jumps so that the floor shakes. The cloud makes him dizzy (the picture on the wall
; tells): jump on his head and the crown is Amigo's. He has two more on the wall. Without any he is a small rat that runs away, and Amigo wears the crown. Up on the
; balcony the rats of the guard. Picture tools/king.py, sprites tools/kinspr.py, music tools/tracks.py (Grieg, faster for each crown; at the end the anthem)
        !to "build/king.bin", plain
        !source "build/kingmain.inc"
        !source "build/king_frames.inc"
NOTHINGS = 1
KING    = 0                     ; objects
CHEESE  = 1                     ; and in the end the crown
RAT1    = 2
RAT2    = 3
NOBJ    = 4
KY      = 142                   ; the king on the floor
KMIN    = 24
KMAX    = 248
        * = OVL
        jmp vload
        jmp vleave
        jmp vinit
        jmp vframe
        jmp vdraw
        jmp minit
        jmp tr_play
P_SPR   = 4                     ; place in the list at PACKED
t_tempo !byte 9
tempos  !byte 9,7,6,9

minit   ldx #5
-       lda k_tune,x            ; the anthem may have been there
        sta tr_lo,x
        dex
        bpl -
        jmp tr_init
anthem  sei
        ldx #5
-       lda a_tune,x
        sta tr_lo,x
        dex
        bpl -
        lda #7
        sta t_tempo
        jsr tr_init
        cli
        rts

vinit   lda #1
        jsr vclear
        lda #136
        sta ox+KING
        lda #KY
        sta oy+KING
        lda #STUNNED            ; roars first
        sta ks
        lda #100
        sta kt
        lda #100
        sta ot+RAT1
        lda #240
        sta ot+RAT2
        lda tempos
        sta t_tempo
        rts

v_vars
ouch    !byte 0
ox      !fill NOBJ,0
oxh     !fill NOBJ,0
oy      !fill NOBJ,0
oyf     !fill NOBJ,0
ovf     !fill NOBJ,0
ovl     !fill NOBJ,0
od      !fill NOBJ,0            ; 0 right, 2 left
os      !fill NOBJ,0            ; cheese: 0 none, 1 flies, 2 lies there. Rats: 0 waits, 1 falls, 2 runs, 3 squashed
ot      !fill NOBJ,0
ks      !byte 0                 ; what the king does
kt      !byte 0                 ; for how long
crowns  !byte 0                 ; taken from him
turn    !byte 0
deaf    !byte 0                 ; frames until a bark works again
cvf     !byte 0                 ; how fast the cheese flies, to the side
cvl     !byte 0
cxf     !byte 0
shake   !byte 0
throws  !byte 0
flame   !byte 0
pgr     !byte 0
rnd     !byte 0
v_end

WALK    = 1
THROW   = 2
CROUCH  = 3
LEAPS   = 4
STUNNED = 5
DIZZY   = 6
BALD    = 7
SMALL   = 8
GONE    = 9

vframe  lda #0
        sta ouch
        jsr fires
        jsr king
        jsr cheese
        ldx #RAT1
        jsr rat
        ldx #RAT2
        jsr rat
        jmp vhurt

; the torches; the floor when it shakes
fires   lda clock
        and #7
        bne +
        lda flame
        eor #1
        sta flame
        clc
        adc #T_fire0
        pha
        ldx #6
        ldy #12
        jsr block
        pla
        ldx #32
        ldy #12
        jsr block
+       lda shake
        beq .rf
        dec shake
        and #4
        beq +
        lda #1
+       ora #0
        beq +
        lda #1                  ; white
        bne ++
+       lda #11
++      sta lv_bg+3
.rf     rts

; ---------------------------------------------------------------- the king
king    ldx #KING
        lda deaf
        beq +
        dec deaf
+       ldy ks
        cpy #SMALL
        bcs .small
        cpy #DIZZY
        bcs .harml
        jsr smells              ; the cloud?
        bcc +
        lda #DIZZY
        sta ks
        ldy crowns
        lda dizzyt,y
        sta kt
        lda #KY
        sta oy+KING
        lda #0
        sta os+CHEESE
        lda #1
        ldy #3
        jsr score
        lda #4
        jmp startsfx
+       jsr hears
        jsr body                ; runs into him?
        bcc .harml
        lda #1
        sta ouch
.harml  ldy ks
        lda k_lo-1,y
        sta .j+1
        lda k_hi-1,y
        sta .j+2
.j      jmp $ffff
dizzyt  !byte 250,210,170
k_lo_   = *
k_lo    !byte <kwalk,<kthrow,<kcrouch,<kleap,<kstun,<kdizzy,<kbald
k_hi    !byte >kwalk,>kthrow,>kcrouch,>kleap,>kstun,>kdizzy,>kbald

.small  bne .rk                 ; just a rat, off he goes
        dec kt
        bmi +
        rts
+       inc kt
        lda #3
        jsr movex
        bcc .rk
        inc ks
.rk     rts

kwalk   dec turn
        bpl +
        jsr toking              ; which way?
        ldy crowns
        lda turns,y
        sta turn
+       jsr kstep
        dec kt
        bne .rk
        inc throws
        lda crowns
        beq .thr
        lda throws
        and #1
        beq .thr
        lda #CROUCH
        ldy #32
        bne knext
.thr    lda #THROW
        ldy #44
knext   sta ks
        sty kt
        rts
turns   !byte 50,38,28
kwait   !byte 110,90,70
kspd    !byte $55,$ff,$ff       ; frames he moves, bits
; his way: od = 0 right when Amigo is to the right
toking  lda xl
        sec
        sbc ox+KING
        sta tmp
        lda xh
        sbc oxh+KING
        bmi .lft
        bne .rgt
        lda tmp
        cmp #12
        bcc .lft
.rgt    lda #0
        beq +
.lft    lda #2
+       sta od+KING
        rts
kstep   lda clock               ; two pixels in three frames, one, or five in four
        and #3
        tay
        lda crowns
        beq .slow
        cmp #1
        beq .one
        cpy #0
        bne .one
        lda #2
        bne .mv
.slow   cpy #0
        beq .rk2
.one    lda #1
.mv     jsr movex
        lda oxh+KING
        bne .rk2
        lda ox+KING
        cmp #KMIN
        bcs +
        lda #KMIN
        sta ox+KING
+       cmp #KMAX
        bcc .rk2
        lda #KMAX
        sta ox+KING
.rk2    rts

backw   ldy crowns              ; on he walks
        lda kwait,y
        tay
        lda #WALK
        jmp knext

kthrow  dec kt
        beq backw
        lda kt
        cmp #24
        bne .rk2
        lda os+CHEESE           ; one at a time
        cmp #1
        beq .rk2
        lda ox+KING
        clc
        adc #32
        sta ox+CHEESE
        lda #0
        adc #0
        sta oxh+CHEESE
        sta oyf+CHEESE
        sta ovf+CHEESE
        sta cxf
        lda #KY-4
        sta oy+CHEESE
        ldx #CHEESE
        jsr fromhim
        lda od,x                ; towards him
        eor #2
        sta od,x
        jsr dist
        lda #0                  ; there in 43 frames on the floor, in 51 up there
        sta cvl
        sta cvf
        ldy #6
        lda yl
        cmp #90
        bcs .tim
        dey
.tim    clc
        lda cvf
        adc tmp
        sta cvf
        bcc +
        inc cvl
+       dey
        bne .tim
        ldy #$fc                ; how high he is
        lda yl
        cmp #120
        bcs +
        dey
        cmp #90
        bcs +
        dey
        dey
+       tya
        sta ovl,x
        lda #1
        sta os,x
        lda #2
        jmp startsfx

kcrouch dec kt
        beq *+5
        jmp .rk2
        lda #LEAPS
        sta ks
        lda #$fc
        sta ovl+KING
        lda #0
        sta ovf+KING
        sta oyf+KING
        lda #2
        jmp startsfx
kleap   ldx #KING
        jsr drop
        jsr kstep
        lda ovl+KING
        bpl *+5
        jmp .rk3
        lda oy+KING
        cmp #KY
        bcs *+5
        jmp .rk3
        lda #KY
        sta oy+KING
        lda #24                 ; the floor shakes: who stands on it falls over
        sta shake
        lda #7
        jsr startsfx
        lda ground
        beq +
        lda yl
        cmp #160
        bcc +
        lda #1
        sta ouch
+       jmp backw

kstun   dec kt
        beq *+5
        jmp .rk3
        jmp backw

kdizzy  dec kt
        beq backwj
        lda ground              ; down on his head?
        beq *+5
        jmp .rk3
        lda vyl
        bpl *+5
        jmp .rk3
        jsr across
        cmp #24
        bcc *+5
        jmp .rk3
        lda yl
        clc
        adc #21
        cmp #KY+4
        bcc .rk3
        cmp #KY+22
        bcs .rk3
        lda #<-1100
        sta vyf
        lda #>-1100
        sta vyl
        lda #10                 ; the crown
        jsr gets
        inc crowns
        ldy crowns
        lda tempos,y
        sta t_tempo
        cpy #3
        beq .over
        lda #BALD
        ldy #90
        jmp knext
backwj  jmp backw
.over   lda #SMALL              ; that was the last one
        ldy #30
        jsr knext
        lda ox+KING
        clc
        adc #12
        sta ox+KING
        bcc +
        inc oxh+KING
+       lda #KY+21
        sta oy+KING
        jsr toking
        lda od+KING
        eor #2
        sta od+KING
        lda #0
        sta os+CHEESE
        lda os+RAT1             ; the guard has had enough, too
        beq +
        lda #3
        sta os+RAT1
+       lda os+RAT2
        beq +
        lda #3
        sta os+RAT2
+       lda #30
        sta ot+RAT1
        sta ot+RAT2
        lda #12
        jsr startsfx
        jsr anthem
        jmp found
.rk3    rts

kbald   dec kt                  ; no crown: takes one from the wall, and then he is angry
        bne +
        lda #CROUCH
        ldy #24
        jmp knext
+
        lda kt
        cmp #45
        bne .rk3
        lda #15
        jsr startsfx
        ldy crowns
        cpy #2
        beq +
        lda #T_wall0
        ldx #CR0X
        bne ++
+       lda #T_wall1
        ldx #CR1X
++      ldy #14
        jmp block
CR0X    = 12
CR1X    = 25

; from the middle of Amigo to the middle of the king, in pixels
across  lda ox+KING
        clc
        adc #12                 ; 24 - 12
        sta tmp
        lda oxh+KING
        adc #0
        sta tmp2
        lda tmp
        sec
        sbc xl
        sta tmp
        lda tmp2
        sbc xh
        beq .ac
        cmp #$ff
        bne .afar
        lda tmp
        beq .afar
        eor #$ff
        clc
        adc #1
        rts
.afar   lda #255
        rts
.ac     lda tmp
        rts
body    jsr across              ; carry set = they touch
        cmp #21
        bcs .bno
        lda oy+KING
        clc
        adc #10
        sta tmp
        lda yl
        clc
        adc #20
        cmp tmp
        rts
.bno    clc
        rts
smells  lda gas                 ; carry set = in the cloud
        beq .bno
        lda oy+KING
        clc
        adc #8
        sta tmp
        lda gasy
        clc
        adc #20
        cmp tmp
        bcc .bno
        sec                     ; gasx - ox: -20 to 44
        lda gasx
        sbc ox+KING
        sta tmp
        lda gasx+1
        sbc oxh+KING
        sta tmp2
        lda tmp
        clc
        adc #20
        tay
        lda tmp2
        adc #0
        bne .bno
        cpy #64
        bcs .bno
        sec
        rts
hears   lda bark
        cmp #17
        bne .rh
        lda deaf
        bne .rh
        lda ks
        cmp #THROW+1
        bcs .rh
        jsr across
        cmp #80
        bcs .rh
        lda yl
        cmp #110
        bcc .rh
        lda #STUNNED
        ldy #50
        jsr knext
        lda #200
        sta deaf
.rh     rts

; ---------------------------------------------------------------- cheese
cheese  ldx #CHEESE
        lda os,x
        beq .rh
        cmp #2
        beq .lies
        jsr falls
        bcs .down
        clc                     ; to the side
        lda cxf
        adc cvf
        sta cxf
        lda cvl
        adc #0
        jsr movex
        lda oxh,x
        beq +
        lda ox,x
        cmp #<284
        bcs .gone
+       jsr dist
        lda tmp
        cmp #13
        bcs .rh
        lda tmp2
        cmp #13
        bcs .rh
        lda #1
        sta ouch
.gone   lda #0
        sta os,x
        rts
.down   lda #2
        sta os,x
        lda #150
        sta ot,x
        lda #15
        jmp startsfx
.lies   lda #0                  ; now it is only food
        dec ot,x
        beq .gone
        jsr dist
        lda tmp
        cmp #14
        bcs .rh
        lda tmp2
        cmp #12
        bcs .rh
        lda #0
        sta os,x
        lda #2
        jmp gets

; ---------------------------------------------------------------- the rats of the guard, on the balcony
rat     lda os,x
        bne .busy
        lda ks
        cmp #SMALL
        bcs .rr
        lda clock
        and #1
        bne .rr
        dec ot,x
        bne .rr
        inc os,x                ; down from the ceiling
        jsr hat
        and #63
        clc
        adc r_x-RAT1,x
        sta ox,x
        lda #0
        sta oxh,x
        sta oyf,x
        sta ovf,x
        sta ovl,x
        lda #16
        sta oy,x
.rr     rts
r_x     !byte 84,156
.busy   cmp #3
        bne +
        dec ot,x
        bne .rr
        lda #0
        sta os,x
        lda #200
        sta ot,x
        rts
+       cmp #2
        beq .runs
        jsr falls
        bcc .bite
        inc os,x
        jsr fromhim
        lda od,x
        eor #2
        sta od,x
.runs   lda #1
        jsr movex
        lda oxh,x
        bne .edge
        lda ox,x
        cmp #76
        bcc .edge
        cmp #220
        bcc .bite
.edge   lda od,x
        eor #2
        sta od,x
        lda #2
        jsr movex
.bite   jsr meets
        tay
        beq .rr
        cpy #2
        bne +
        lda #1
        sta ouch
        rts
+       lda #3                  ; a bark frightens it to death
        sta os,x
        lda #30
        sta ot,x
        lda #4
        jsr startsfx
        lda #2
        ldy #3
        jmp score

; ---------------------------------------------------------------- sprites, after draw
vdraw   lda #0
        sta $d027
        lda #7
        sta $d029
        sta scol+8
        sta s7_col
        lda #2
        sta $d02b
        sta scol+10
        lda #9
        sta scol+2
        sta scol+4
        lda #%11111110
        sta s7_mc
        ldx #RAT1
        ldy #3
        jsr drat
        ldx #RAT2
        ldy #5
        jsr drat
        ldx #CHEESE
        lda os,x
        beq +
        jsr place
        lda os,x
        lsr
        bne ++
        lda clock
        lsr
        lsr
        lsr
        and #1
++      clc
        adc #F_CHEESE
        cmp #F_CHEESE+2
        bcc ++
        lda #F_CHEESE
++      ldx #7
        jsr vspr
+       lda crowns              ; he wears it
        cmp #3
        bne +
        jsr wear
+       ldy ks
        cpy #GONE
        bne *+5
        jmp .rv
        ldx #KING
        jsr place
        cpy #SMALL
        bne *+5
        jmp .srat
        ldy ks                  ; which body
        lda #0
        cpy #THROW
        bne +
        lda #6
        bne .bd
+       cpy #WALK
        bne .bd
        lda clock
        and #8
        beq .bd
        lda clock
        and #16
        lsr
        lsr
        lsr
        clc
        adc #2
.bd     clc
        adc #F_KBODY
        sta tmp
        lda py
        pha
        clc
        adc #21
        sta py
        ldx #10
        jsr pair
        pla
        sta py
        ldy ks                  ; which head
        lda od+KING
        eor #2                  ; looks where he goes
        cpy #WALK
        beq .hd
        lda #4
        cpy #THROW
        beq .hd
        cpy #STUNNED
        beq .hd
        lda #6
        cpy #DIZZY
        beq .low
        lda #8
        cpy #BALD
        beq .bald
        lda #4
        cpy #CROUCH
        bne .hd
.low    pha                     ; the head between the shoulders
        lda clock
        lsr
        lsr
        lsr
        and #1
        adc #4
        adc py
        sta py
        pla
        bne .hd
.bald   lda kt
        cmp #45
        lda #10
        bcs .hd
        lda #4                  ; a new one on
.hd     clc
        adc #F_KTOP
        sta tmp
        ldx #8
        jsr pair
        lda ks
        cmp #DIZZY
        bne .rv
        lda #KING               ; stars, till he comes to
        tax
        lda kt
        cmp #50
        bcs +
        and #4
        beq .rv
+       jsr place
        lda px
        clc
        adc #16
        sta px
        bcc +
        inc pxh
+       lda py
        sec
        sbc #8
        sta py
        lda clock
        lsr
        lsr
        and #3
        clc
        adc #F_STARS
        ldx #7
        jmp vspr
.srat   lda od+KING
        eor #2
        sta tmp
        lda clock
        lsr
        lsr
        and #1
        ora tmp
        eor #2
        clc
        adc #F_RAT
        ldx #11
        ldy #1                  ; white all the same
        sty scol+10
        jmp vspr
.rv     rts
; picture tmp in sprite x, the next one 24 pixels to the right in x + 1
pair    lda tmp
        jsr vspr
        lda px
        clc
        adc #24
        sta px
        bcc +
        inc pxh
+       inx
        lda tmp
        clc
        adc #1
        jsr vspr
        lda px
        sec
        sbc #24
        sta px
        bcs +
        dec pxh
+       rts
drat    lda os,x
        beq .rd
        sty twox
        jsr place
        lda os,x
        cmp #3
        bne +
        lda clock
        and #2
        beq .rd
+       lda clock
        lsr
        lsr
        and #1
        ora od,x
        clc
        adc #F_RAT
        ldx twox
        jmp vspr
.rd     rts
; the crown on Amigo's head
wear    lda dir
        lsr
        tay
        lda xl
        clc
        adc w_x,y
        sta px
        lda xh
        adc #0
        sta pxh
        lda yl
        clc
        adc #50-19
        ldy ground
        bne +
        sec
        sbc #1
+       sta py
        lda #F_CROWN
        ldx #7
        jmp vspr
w_x     !byte 5,0

        !zone z_ylib {
        !source "src/ylib.asm"
        }
        !zone z_vlib {
        !source "src/vlib.asm"
        }
        !zone z_tracks {
        !source "src/tracks.asm"
        }
        !source "build/tune_king.inc"
        !source "build/tune_song.inc"
k_tune  !byte <tr0,<tr1,<tr2,>tr0,>tr1,>tr2
a_tune  !byte <sg0,<sg1,<sg2,>sg0,>sg1,>sg2
        !source "build/king_tiles.inc"
        !if * > $c000 { !error "too long: the king" }
!warn "king ends at ", *
