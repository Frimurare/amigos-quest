; ---------------------------------------------------------------- the office, group 9. Assembled by itself for OVL ($b000), like src/living.asm.
; lv_kind 15: the chair rolls (a fart is its engine), the printer makes paper planes, the keyboard writes a mail, two computer mice have come alive,
; the coffee maker spits, a spark runs along the cable. The way out is the tank on the desk.
; Picture tools/office.py, sprites tools/offspr.py
        !to "build/off.bin", plain
        !source "build/offmain.inc"
        !source "build/off_frames.inc"
NOTHINGS = 1
px      = $30
pxh     = $31
py      = $32
DIGCOL  = 36
DESKY   = 128-21
        * = OVL
        jmp vload
        jmp vleave
        jmp vinit
        jmp vframe
        jmp vdraw
        jmp minit2
        jmp music2

P_SPR   = 4                     ; place in the list at PACKED
MOUSE   = 0                     ; the objects
PLANE   = 1
DROP    = 2
CHAIR   = 3

vload   lda #>YSPR
        ldx #>YSAVE
        jsr copy9
        ldy #P_SPR
        lda #>YSPR
        jmp blob
vleave  lda #0
        sta $d027
        sta $d029
        sta $d02b
        lda #>YSAVE
        ldx #>YSPR
        jmp copy9

NCM     = 2                     ; computer mice, one at a time
vinit   lda #1
        sta door                ; a lost life unpacks the picture again
        sta mgone
        sta mgone+1
        ldx #v_end-v_vars-1
        lda #0
-       sta v_vars,x
        dex
        bpl -
        lda nitems
        clc
        adc #NCM+1              ; and the mail
        sta left
        lda #NCM
        sta tocome
        lda #100
        sta mt
        lda #120
        sta pt
        lda #150
        sta ct
        lda #90
        sta spt
        lda #255
        sta key
        lda #1
        sta os+CHAIR
        lda #142
        sta oy+CHAIR
        lda #120
        sta ox+CHAIR
        ldy #7                  ; black letters
        lda #0
-       sta TEXTC,y
        sta TEXTC+40,y
        sta TEXTC+80,y
        sta TEXTC+120,y
        dey
        bpl -
        rts

v_vars
ouch    !byte 0
ox      !fill 4,0
oxh     !fill 4,0
oy      !fill 4,0
od      !fill 4,0               ; 0 right, 2 left
os      !fill 4,0               ; 0 gone, 1 here, 2 dead. The plane: 1 = a sheet comes out, 2 = flies. The drop: 1 flies, 2 lies
ot      !fill 4,0
odx     !fill 4,0               ; how far it moved in this frame
riding  !byte 0                 ; object + 1
rsurf   !byte 0                 ; the line he stood on
tocome  !byte 0
mt      !byte 0
pt      !byte 0
ct      !byte 0
chf     !byte 0                 ; the chair: fraction, speed
chl     !byte 0
chh     !byte 0
chv     !byte 0                 ; which side it shows
dvx     !byte 0                 ; the drop
dvyf    !byte 0
dvy     !byte 0
dyf     !byte 0
spt     !byte 0                 ; the spark: frames until it starts, then its column
spc     !byte 0
key     !byte 0
typed   !byte 0
sent    !byte 0                 ; 0 writes, 1 sent, 2 "now take a swim"
sentt   !byte 0
napped  !byte 0
rnd     !byte 0
csec    !byte 0                 ; (src/ylib.asm wants these two)
nth     !byte 0
v_end

vframe  lda #0
        sta ouch
        jsr chair
        jsr plane
        jsr ride
        jsr cmouse
        jsr coffee
        jsr spark
        jsr keys
        jsr tank
        jsr nap
        lda won
        bne .r
        lda ouch
        beq .r
        lda safe
        bne .r
        jmp hurt2               ; may start the level again: nothing after this
.r      rts

hat     lda rnd                 ; a number out of the hat
        asl
        bcc +
        eor #$1d
+       eor clock
        adc #7
        sta rnd
        rts

; ---------------------------------------------------------------- the chair. It rolls until it stops by itself
CHMIN   = 66
CHMAX   = 268
PUFF_   = 1150                  ; the push of a fart
STEP_   = 330                   ; of somebody who jumps onto it
chair   lda riding
        cmp #CHAIR+1
        bne .roll
        lda nogas               ; he has just let one go
        cmp #100
        bne .roll
        lda #<PUFF_
        ldy #>PUFF_
        jsr push
.roll   sec                     ; speed - speed / 32
        lda chl
        sta tmp
        lda chh
        ldx #5
-       cmp #$80
        ror
        ror tmp
        dex
        bne -
        sta tmp2
        sec
        lda chl
        sbc tmp
        sta chl
        lda chh
        sbc tmp2
        sta chh
        bne .rolls
        lda chl
        cmp #32
        bcs .rolls
        lda #0
        sta chl
.rolls  clc
        lda chf
        adc chl
        sta chf
        lda #0
        adc chh
        sta odx+CHAIR
        tay                     ; sign
        clc
        adc ox+CHAIR
        sta ox+CHAIR
        lda oxh+CHAIR
        adc #0
        cpy #$80
        bcc +
        sbc #1
+       sta oxh+CHAIR
        tya
        beq .turns
        bpl .right
        lda oxh+CHAIR           ; the left end
        bmi .lwall
        bne .turns
        lda ox+CHAIR
        cmp #CHMIN
        bcs .turns
.lwall  lda #CHMIN
        ldy #0
        beq .bump
.right  lda oxh+CHAIR
        beq .turns
        lda ox+CHAIR
        cmp #<CHMAX
        bcc .turns
        lda #<CHMAX
        ldy #>CHMAX
.bump   sta ox+CHAIR
        sty oxh+CHAIR
        lda #0
        sta odx+CHAIR
        sec                     ; back at half the speed
        lda #0
        sbc chl
        sta chl
        lda #0
        sbc chh
        cmp #$80
        ror
        sta chh
        ror chl
        lda #10
        jsr startsfx
.turns  lda chh                 ; fast: it spins
        bpl +
        eor #$ff
+       cmp #1
        bcc .rs
        tay
        lda clock
        and #7
        cpy #3
        bcc +
        and #3
+       bne .rs
        inc chv
        lda chv
        and #3
        sta chv
.rs     rts
; a push of a, y in the direction he looks
push    ldx dir
        bne +
        clc
        adc chl
        sta chl
        tya
        adc chh
        sta chh
        rts
+       sta tmp
        sty tmp2
        sec
        lda chl
        sbc tmp
        sta chl
        lda chh
        sbc tmp2
        sta chh
        rts

; ---------------------------------------------------------------- the printer: a sheet comes out, becomes a plane and takes off to the left
plane   ldx #PLANE
        lda #0
        sta odx+PLANE
        lda os+PLANE
        beq .waits
        cmp #1
        beq .prints
        lda clock               ; flies
        and #3
        beq .climbs
        dec odx+PLANE
        lda #1
        jsr movex
        bcs .gone
.rp     rts
.climbs        lda oy+PLANE
        cmp #55
        bcc .rp
        dec oy+PLANE
        rts
.gone   lda #0
        sta os+PLANE
        lda #200
        sta pt
        rts
.waits  lda ground              ; somebody jumps on the printer: at once
        beq +
        lda yl
        cmp #104-21
        bne +
        lda xl
        cmp #198
        bcc +
        cmp #238
        bcs +
        lda pt
        cmp #12
        bcc +
        lda #12
        sta pt
+       dec pt
        bne .rp
        lda #1
        sta os+PLANE
        lda #2
        sta od+PLANE
        lda #60
        sta ot+PLANE
        lda #214
        sta ox+PLANE
        lda #0
        sta oxh+PLANE
        lda #88
        sta oy+PLANE
        lda #9
        jmp startsfx
.prints dec ot+PLANE
        bne +
        lda #2
        sta os+PLANE
        lda #2
        jmp startsfx
+       lda clock
        and #3
        bne .rp
        dec odx+PLANE
        lda #1
        jmp movex

; ---------------------------------------------------------------- Amigo rides on the chair or on the plane
ride    lda riding
        beq .none
        tax
        dex
        lda os,x
        beq .off
        lda yl                  ; (it does not matter that he passes the lid of the tank on his way)
        clc
        adc #21
        cmp rsurf
        bne .off
        jsr above
        bcs .off
        lda odx,x               ; goes along
        beq .on
        bmi .left
        clc
        adc xl
        sta xl
        bcc .on
        inc xh
        lda xl
        cmp #<297
        bcc .on
        lda #<296
        sta xl
        bne .on
.left   clc
        adc xl
        sta xl
        bcs .on
        dec xh
        bpl .on
        lda #0
        sta xl
        sta xh
        beq .off                ; the plane has left the room
.on     lda oy,x
        clc
        adc r_surf,x
        sta rsurf
        sec
        sbc #21
        sta yl
        lda #1
        sta ground
        lda #0
        sta vyf
        sta vyl
        rts
.off    lda #0
        sta riding
.none   lda ground
        bne .rr
        lda vyl
        bmi .rr
        ldx #PLANE
        jsr .lands
        bcc .rr
        ldx #CHAIR
.lands  lda os,x
        beq .no
        lda oy,x
        clc
        adc r_surf,x
        sta tmp2
        clc
        adc #2
        cmp oldfeet             ; the feet were above it
        bcc .no
        lda yl
        clc
        adc #21
        cmp tmp2                ; and are below now
        bcc .no
        jsr above
        bcs .no
        txa
        clc
        adc #1
        sta riding
        cpx #CHAIR
        bne .yes
        lda joy                 ; runs onto it: it rolls
        and #12
        beq .yes
        lda #<STEP_
        ldy #>STEP_
        jsr push
        ldx #CHAIR
.yes    jsr .on
        clc
        rts
.no     sec
.rr     rts
; Amigo's middle over object x? carry clear = yes
above   sec
        lda xl
        sbc ox,x
        sta tmp
        lda xh
        sbc oxh,x
        sta frame
        clc
        lda tmp
        adc r_off,x
        sta tmp
        lda frame
        adc #0
        bne +
        lda tmp
        cmp r_wide,x
        rts
+       sec
        rts
r_surf  !byte 0,14,0,20         ; its top line under oy
r_off   !byte 0,14,0,6          ; how far out he can stand
r_wide  !byte 0,28,0,38

; ---------------------------------------------------------------- the computer mice run on the desk
cmouse  ldx #MOUSE
        lda os
        bne .here
        lda tocome
        beq .rm
        lda mt
        beq +
        dec mt
        rts
+       lda #1
        sta os
        lda #DESKY
        sta oy
        ldy #0                  ; at the end where he is not
        jsr half
        cmp #100
        bcs +
        ldy #1
+       lda cm_x,y
        sta ox
        lda cm_xh,y
        sta oxh
        lda cm_d,y
        sta od
        lda #30                 ; stands still first
        sta ot
.rm     rts
cm_x    !byte 92,<290
cm_xh   !byte 0,>290
cm_d    !byte 0,2
.here   cmp #1
        beq .lives
        dec ot                  ; clicked: blinks and is gone
        bne .rm
        lda #0
        sta os
        lda #100
        sta mt
        rts
.lives  lda ot
        beq .runs
        dec ot
        jmp .meets
.runs   lda clock
        and #1
        clc
        adc #1
        ldy tocome              ; the second one is faster
        cpy #2
        beq +
        lda #2
+       jsr movex
        lda oxh
        bne .rend
        lda ox
        cmp #90
        bcs .mid
        lda #0
        beq .turn
.rend   lda ox
        cmp #<294
        bcc .mid
        lda #2
.turn   sta od
.mid    lda clock               ; stops now and then, like a mouse
        and #63
        bne .meets
        jsr hat
        and #3
        bne .meets
        lda #35
        sta ot
.meets  jsr ingas               ; the cloud makes it dizzy
        bcc +
        lda #150
        sta ot
+       jsr dist
        lda bark                ; a bark turns it round
        cmp #17
        bne .near
        lda tmp
        cmp #80
        bcs .near
        lda tmp2
        cmp #24
        bcs .near
        sec
        lda ox
        sbc xl
        lda oxh
        sbc xh
        lda #0
        bcs +
        lda #2
+       sta od
.near   lda tmp
        cmp #18
        bcs .rm2
        lda tmp2
        cmp #18
        bcs .rm2
        lda ot
        cmp #36
        bcs .click              ; dizzy: from any side
        lda ground
        bne .bite
        lda oy
        sec
        sbc yl
        bcc .bite
        cmp #3
        bcc .bite
        ldy vyl                 ; on his way up: nothing
        bmi .rm2
        lda #<-900
        sta vyf
        lda #>-900
        sta vyl
.click  lda #2
        sta os
        lda #45
        sta ot
        dec tocome
        lda #8
        jsr startsfx
        lda #5
        ldy #3
        jsr score
        jmp found
.bite   lda tmp
        cmp #15
        bcs .rm2
        lda tmp2
        cmp #11
        bcs .rm2
        inc ouch
.rm2    rts
half    lda xh                  ; the middle of Amigo, in half pixels
        lsr
        lda xl
        ror
        clc
        adc #6
        rts

; ---------------------------------------------------------------- the coffee maker gurgles, then it spits
coffee  ldx #DROP
        lda os+DROP
        bne .flies
        dec ct
        beq .spit
        lda ct
        cmp #30
        bne .rc
        lda #13                 ; gurgles
        jmp startsfx
.spit   lda #1
        sta os+DROP
        lda #<270
        sta ox+DROP
        lda #>270
        sta oxh+DROP
        lda #92
        sta oy+DROP
        lda #2
        sta od+DROP
        jsr hat
        and #1
        clc
        adc #1
        sta dvx                 ; near or far
        lda #0
        sta dvyf
        lda #<-3
        sta dvy
.rc     rts
.flies  cmp #2
        beq .lies
        clc
        lda dvyf
        adc #40
        sta dvyf
        bcc +
        inc dvy
+       clc
        lda dyf
        adc dvyf
        sta dyf
        lda oy+DROP
        adc dvy
        sta oy+DROP
        lda dvx
        jsr movex
        lda oy+DROP
        cmp #DESKY
        bcc .hot
        lda #DESKY
        sta oy+DROP
        lda #2
        sta os+DROP
        lda #90
        sta ot+DROP
        bne .hot
.lies   dec ot+DROP
        bne .hot
        lda #0
        sta os+DROP
        jsr hat
        and #63
        adc #100
        sta ct
        rts
.hot    jsr dist
        lda tmp
        cmp #11
        bcs .rc
        lda tmp2
        cmp #11
        bcs .rc
        inc ouch
        rts

; ---------------------------------------------------------------- the spark runs along the cable from the right to the left
CABLE   = SCREEN+22*40
CABC    = $d800+22*40
CAB0    = 27                    ; columns
CAB1    = 38
spark   lda spc
        bne .run
        dec spt
        lda spt
        beq .start
        cmp #28                 ; it crackles in the socket first
        bcs .rk
        and #3
        bne .rk
        lda spt
        and #4
        beq .dark
        ldy #CAB1
        bne .show
.dark   ldy #CAB1
        bne .cable
.start  lda #CAB1
        sta spc
        lda #1
        jsr .noise
.run    ldy spc
        lda clock
        and #3
        bne .burn
        jsr .cable
        dey
        cpy #CAB0
        bcs +
        lda #0                  ; that was the end
        sta spc
        jsr hat
        and #63
        adc #110
        sta spt
.rk     rts
+       sty spc
        jsr .show
.burn   lda yl                  ; on the floor and close?
        cmp #150
        bcc .rk
        lda riding
        bne .rk
        lda spc
        asl
        asl
        adc #2
        sta tmp
        jsr half
        sec
        sbc tmp
        bcs +
        eor #$ff
        adc #1
+       cmp #8
        bcs .rk
        inc ouch
        rts
.show   lda clock
        and #4
        lsr
        lsr
        clc
        adc #sp1_c              ; the two pictures lie behind one another
        sta CABLE,y
        lda #15
        sta CABC,y
        rts
.cable  lda #cab_c
        sta CABLE,y
        lda #9
        sta CABC,y
        rts
.noise  lda sfx
        bne .rk
        lda #10
        jmp startsfx

; ---------------------------------------------------------------- the keyboard: every new key writes the next letter of the mail
KEYS    = SCREEN+15*40+12
TEXT    = SCREEN+8*40+12
TEXTC   = $d800+8*40+12
MAILL   = 28                    ; letters, with the gaps
keys    ldy #255
        lda ground
        beq .nokey
        lda yl
        cmp #120-21
        bne .nokey
        lda xh
        bne .nokey
        lda xl
        clc
        adc #12-96
        bcc .nokey
        lsr
        lsr
        lsr
        cmp #8
        bcs .nokey
        tay
.nokey  cpy key
        beq .writes
        ldx key
        bmi +
        lda #kyu_c
        sta KEYS,x
+       sty key
        tya
        bmi .writes
        lda #kyd_c
        sta KEYS,y
        lda sent
        bne .writes
        lda #8
        jsr startsfx
        ldx typed
-       lda t_mail,x
        inx
        cmp #0                  ; no gaps
        beq -
        stx typed
        pha
        dex
        jsr .cell
        pla
        sta (ptr),y
        lda typed
        cmp #MAILL
        bcc .writes
        lda #1                  ; sent!
        sta sent
        lda #25
        sta sentt
.writes lda sentt
        beq .rq
        dec sentt
        bne .rq
        ldx #0                  ; all 32 letters
-       jsr .cell
        lda sent
        cmp #2
        lda t_sent,x
        bcc +
        lda t_swim,x
+       sta (ptr),y
        inx
        cpx #32
        bne -
        lda sent
        cmp #2
        bcs .rq
        lda #5
        ldy #3
        jsr score
        jsr heal
        lda #3
        jsr startsfx
        jmp found
.rq     rts
; x = letter 0-31 -> ptr, y
.cell   txa
        lsr
        lsr
        lsr
        tay
        lda tx_lo,y
        sta ptr
        lda tx_hi,y
        sta ptr+1
        txa
        and #7
        tay
        rts
tx_lo   !for i,0,3 { !byte <(TEXT+i*40) }
tx_hi   !for i,0,3 { !byte >(TEXT+i*40) }

; ---------------------------------------------------------------- everything found: the lid of the tank is open. It says so on the screen
LID     = $d800+12*40+22
tank    lda open
        beq .rt
        lda sent
        cmp #2
        beq +
        lda #2
        sta sent
        lda #50                 ; "sent" first
        sta sentt
+       lda clock
        and #8
        beq +
        lda #<-2
+       clc                     ; green and light blue in turns
        adc #8+5
        sta LID
        sta LID+1
.rt     rts

; ---------------------------------------------------------------- his own bed: three seconds of rest heal one heart, once
nap     lda napped
        bne .rn
        lda idle+1
        bne .rn
        lda idle
        cmp #150
        bne .rn
        lda hearts
        cmp #3
        bcs .rn
        lda xh
        bne .rn
        lda xl
        cmp #46
        bcs .rn
        lda yl
        cmp #163
        bne .rn
        inc napped
        jsr heal
        lda #3
        jmp startsfx
.rn     rts

; ---------------------------------------------------------------- sprites, after draw. 2-5: the mouse and the plane, below the desk the four parts of the chair
vdraw   lda #0
        sta $d027
        sta $d029
        sta $d02b
        sta scol+8              ; the chair is black
        sta scol+10
        lda #2
        sta scol+2
        lda #15
        sta scol+4
        lda #9
        sta s7_col
        lda #%11101010
        sta s7_mc
        ldx #MOUSE
        lda os
        beq .nomouse
        cmp #2
        bne +
        lda clock
        and #4
        beq .nomouse
+       jsr place
        lda ot
        cmp #36
        bcc +
        and #2                  ; dizzy: shakes
        beq +
        inc px
        bne +
        inc pxh
+       lda #0
        ldy ot
        bne +
        lda clock
        and #4
+       clc
        adc #F_CMOUSE
        adc od
        ldx #2
        jsr spr
        lda s_ptr+2
        clc
        adc #1
        inx
        jsr spr
.nomouse
        lda os+PLANE
        beq .noplane
        ldx #PLANE
        jsr place
        lda #F_PAPER+2
        ldy os+PLANE
        cpy #1
        bne +
        lda #F_PAPER
+       ldx #4
        jsr spr
        lda s_ptr+4
        clc
        adc #1
        inx
        jsr spr
.noplane
        lda os+DROP
        beq .nodrop
        ldx #DROP
        jsr place
        lda clock
        lsr
        lsr
        lsr
        lda #F_DROP
        adc #0
        ldx #7
        jsr spr
.nodrop ldy chv
        lda ch_f,y
        ldx #3
-       clc
        sta s_ptr+8,x
        sbc #0                  ; one less
        dex
        bpl -
        lda ox+CHAIR
        clc
        adc #24
        sta s_x+8
        sta s_x+9
        lda oxh+CHAIR
        adc #0
        beq +
        lda #%00001100
+       sta l_msb
        lda ox+CHAIR
        clc
        adc #48
        sta s_x+10
        sta s_x+11
        lda oxh+CHAIR
        adc #0
        beq +
        lda l_msb
        ora #%00110000
        sta l_msb
+       lda oy+CHAIR
        clc
        adc #50
        sta s_y+8
        sta s_y+10
        adc #21
        sta s_y+9
        sta s_y+11
        lda #%00111100
        sta l_on
        rts
ch_f    !byte F_CHAIR+3,F_CHAIR+7,F_CHAIR+11,F_CHAIR+7

        !zone z_ylib {
        !source "src/ylib.asm"
        }
        !source "build/off_tiles.inc"
        !if * > $c000 { !error "too long: the office" }
!warn "office ends at ", *
