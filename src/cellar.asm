; ---------------------------------------------------------------- the basement, group 6. Assembled by itself, for OVL ($b000), and packed with its levels like
; src/yard.asm. lv_kind 8 the laundry room, 9 the sauna, 10 the bonus room: the turning drum of the washing machine
        !to "build/cellar.bin", plain
HOTTUNE = 1
        !source "build/cellmain.inc"
        !source "build/cell_frames.inc"
px      = $30
pxh     = $31
py      = $32
DIGCOL  = 4
        * = OVL
        jmp cload
        jmp cleave
        jmp cinit
        jmp cframe
        jmp cdraw
        jmp cminit
        jmp cmusic

P_ROOM  = 0                     ; places in the list at PACKED
P_BONUS = 4
P_SPR   = 8
P_PART2 = 10

cload   lda #>YSPR
        ldx #>YSAVE
        jsr copy9
        lda #0
        sta dug
        ldy #P_SPR
        lda #>YSPR
        jsr blob
        ldy #P_PART2
        lda #>PART2
        jmp blob
cleave  lda #0
        sta $d029
        sta $d02b
        lda #>YSAVE
        ldx #>YSPR
        jmp copy9

cminit  lda lv_kind
        cmp #9
        beq +
        jmp minit2
+       lda #20
        sta nstep
        jmp night_init
cmusic  lda lv_kind
        cmp #9
        beq +
        jmp music2
+       jmp night
nstep   !byte 20

cinit   lda #1
        sta door                ; a lost life unpacks the picture again
        sta mgone
        sta mgone+1
        ldx #c_end-c_vars-1
        lda #0
-       sta c_vars,x
        dex
        bpl -
        lda bfound+1            ; every bonus room once in a game, a lost life does not open it again
        beq +
        inc used
+
        lda nitems
        ldx lv_kind
        cpx #9
        beq .sau
        clc
        adc #1                  ; the hole of the mice counts too
        sta left
        ldx #4
-       lda b_x,x
        sta ox,x
        lda b_y,x
        sta oy,x
        lda b_s,x
        sta os,x
        lda b_t,x
        sta ot,x
        dex
        bpl -
        lda #IDLE
        sta wt
        lda #60
        sta mt
        lda #75
        sta acool
        rts
.sau    sta left
        lda #255
        sta slc
        rts
;             spiders: on the pipe, on the floor; two mice; the laundry basket
b_x     !byte 248,220,0,0,48
b_y     !byte SPY,163,163,163,TOWER
b_s     !byte 1,1,0,0,0
b_t     !byte 0,200,0,0,0

c_vars
ouch    !byte 0
ox      !fill 5,0
oxh     !fill 5,0
oy      !fill 5,0
od      !fill 5,0               ; 0 right, 2 left
os      !fill 5,0
ot      !fill 5,0
oacc    !fill 5,0
wst     !byte 0                 ; washing machine: 0 waits with an open door, 1 rattles, 2 spins
wt      !byte 0                 ; quarters of a second or so left of that
used    !byte 0                 ; been in the drum
push    !byte 0                 ; frames Amigo is thrown to the right
acool   !byte 0                 ; frames until the spider comes down again
atgt    !byte 0                 ; how far
afast   !byte 0
tcol    !byte 0                 ; column of its thread
mt      !byte 0                 ; until the next mouse
mdirn   !byte 0
ncaught !byte 0
bvy     !byte 0                 ; the basket falls
csec    !byte 0                 ; the drum: seconds and frames left, 255 = time is up
cfrm    !byte 0
nth     !byte 0
ang     !byte 0                 ; the drum turns
rid     !byte 0                 ; Amigo on lifter 1-3
lx      !fill 3,0
ly      !fill 3,0
gph     !byte 0
gwt     !byte 0
gc1     !byte 0
okx     !byte 0
oky     !byte 0
whirl   !byte 0
heatf   !byte 0                 ; the sauna
heat    !byte 0
wet     !byte 0
dipd    !byte 0                 ; has had his dip, until he stands on something again
spl     !byte 0                 ; frames left of the splash
sst     !byte 0                 ; frames of steam left
slc     !byte 0                 ; where he stands on a bench: column, row, how long
slr     !byte 0
slt     !byte 0
fs      !byte 0                 ; the foot: 0 rests, 1 wiggles its toes, 2 kicks, 3 is gone, 4 has kicked
ft      !byte 0
fx      !byte 0
c_end
        !if c_end-c_vars > 127 { !error "too many" }

cframe  lda #0
        sta ouch
        lda lv_kind
        cmp #9
        beq .sauna
        cmp #10
        bne +
        jmp indrum
+       jsr washer
        lda lv_kind             ; went into the machine?
        cmp #8
        bne .r
        jsr hanger
        jsr dasher
        jsr cmice
        jsr basket
        jsr fling
        jmp .end
.sauna  jsr heatup
        jsr slats
        jsr foot
        jsr bucket
        jsr steam
        jsr fling
.end    lda ouch
        beq .r
        lda safe
        bne .r
        jmp hurt2               ; may start the level again: nothing after this
.r      rts

; thrown to the right until he lands
fling   lda push
        beq .r
        dec push
        cmp #34
        bcs +
        lda ground
        beq +
        lda #0
        sta push
        rts
+       lda xl
        clc
        adc #2
        sta xl
        bcc .r
        inc xh
        rts
leap    lda #<LEAPV             ; ow
        sta vyf
        lda #>LEAPV
        sta vyl
        lda #0
        sta ground
        rts
; carry clear = Amigo's x is within y of a (a >= y, both under 256)
near    sta tmp
        sty tmp2
        lda xh
        bne .far
        lda xl
        sec
        sbc tmp
        bcs +
        eor #$ff
        adc #1
+       cmp tmp2
        rts
.far    sec
        rts

; ---------------------------------------------------------------- the washing machine: open, then it rattles, then it spins and shakes off whoever is on it
IDLE    = 110                   ; times four frames
TOWER   = 8*8-21                ; Amigo's height on top of it
washer  lda clock
        and #3
        beq +
        jmp .test
+       dec wt
        bne .wanim
        inc wst
        lda wst
        cmp #3
        bcc +
        lda #0
        sta wst
+       tax
        lda w_time,x
        sta wt
        lda #8+5                ; the lamp: green, red
        cpx #0
        beq +
        lda #8+2
+       sta $d800+15*40+7
        txa
        beq +
        lda #1
+       ora used
        jmp window
.wanim  lda wst
        beq .test
        lda clock
        and #15
        bne +
        lda sfx
        bne +
        lda #10
        jsr startsfx
+       lda wst
        cmp #2
        bne .test
        lda clock
        lsr
        lsr
        and #1
        adc #1
        jsr window
.test   lda wst
        cmp #2
        bne .open
        lda ground              ; on top of it while it spins?
        beq .wr
        lda yl
        cmp #TOWER
        bne .wr
        lda #40
        ldy #46
        jsr near
        bcs .wr
        jsr leap
        lda #42
        sta push
        lda #2
        jmp startsfx
.open   ora used
        bne .wr
        lda ground              ; jumps in
        bne .wr
        lda #36
        ldy #9
        jsr near
        bcs .wr
        lda yl
        cmp #122
        bcc .wr
        cmp #150
        bcs .wr
        jmp godrum
.wr     rts
w_time  !byte IDLE,16,42
; the round window, 4 x 4 cells: a = 0 open, 1 and 2 clothes going round
window  asl
        asl
        asl
        asl
        clc
        adc lv_ring
        ldx #0
-       ldy w_at,x
        sta SCREEN+17*40+4,y
        pha
        lda #8+6
        sta $d800+17*40+4,y
        pla
        clc
        adc #1
        inx
        cpx #16
        bne -
        rts
w_at    !byte 0,1,2,3,40,41,42,43,80,81,82,83,120,121,122,123

; ---------------------------------------------------------------- a house spider under the pipe: follows him, and comes down on its thread
; os 1 follows, 2 shivers, 3 comes down, 4 hangs there, 5 has fallen, 6 climbs up again
SPY     = 60
hanger  ldx #0
        lda os
        cmp #5
        bne +
        jmp .fallen
+       jsr ingas
        bcc +
        jsr unthread
        lda #0
        sta oacc
        jmp dizzy
+       jsr dist
        lda bark                ; a bark sends it up
        cmp #17
        bne .nob
        lda os
        cmp #2
        bcc .nob
        lda tmp
        cmp #60
        bcs .nob
        lda tmp2
        cmp #70
        bcs .nob
        lda #6
        sta os
        lda #2
        sta afast
.nob    lda os
        cmp #1
        bne +
        jmp .follow
+
        lda tmp
        cmp #13
        bcs +
        lda tmp2
        cmp #13
        bcs +
        inc ouch
+       lda os
        cmp #2
        beq .shiver
        cmp #3
        beq .down
        cmp #4
        beq .hangs
        ; climbs
        lda oy
        sec
        sbc #1
        sbc afast
        sta oy
        lsr
        lsr
        lsr
        clc
        adc #1
        jsr terase
        lda oy
        cmp #SPY+1
        bcs .hr
        lda #SPY
        sta oy
        lda #1
        sta os
        lda #90
        sta acool
        lda #0
        sta afast
        lda #8
        jmp terase
.shiver dec ot
        bne .hr
        inc os
.hr     rts
.down   lda oy
        lsr
        lsr
        lsr
        jsr tput
        lda oy
        clc
        adc #2
        sta oy
        cmp atgt
        bcc .hr
        lda #4
        sta os
        lda #45
        sta ot
        rts
.hangs  dec ot
        bne .hr
        lda #6
        sta os
        rts
.follow lda acool
        beq +
        dec acool
+       lda tmp                 ; above him, he is under the pipe, and on a whole column?
        cmp #9
        bcs .walk
        lda acool
        ora safe
        bne .walk
        lda yl
        cmp #75
        bcc .walk
        lda ox
        and #7
        bne .walk
        lda oxh
        lsr
        lda ox
        ror
        lsr
        lsr
        clc
        adc #1
        sta tcol
        lda yl
        cmp #158
        bcc +
        lda #158
+       sta atgt
        lda #2
        sta os
        lda #24
        sta ot
        lda #8
        jmp startsfx
.walk   lda clock
        and #1
        beq .hr
        lda ox
        cmp xl
        lda oxh
        sbc xh
        bcs .wleft
        lda oxh                 ; not further than 288
        beq +
        lda ox
        cmp #<288
        bcs .hr2
+       inc ox
        bne .hr2
        inc oxh
.hr2    rts
.wleft  lda oxh
        bne +
        lda ox
        cmp #113
        bcc .hr2
        cmp xl
        beq .hr2
+       lda ox
        bne +
        dec oxh
+       dec ox
        rts
.fallen lda oy
        cmp #163
        bcs +
        adc #3
        sta oy
        cmp #163
        bcc .hr2
        lda #163
        sta oy
+       dec ot
        bne .hr2
        lda #6                  ; up again on a new thread
        sta os
        lda oxh
        lsr
        lda ox
        ror
        lsr
        lsr
        clc
        adc #1
        sta tcol
        ldy #8
-       tya
        pha
        jsr tput
        pla
        tay
        iny
        cpy #21
        bne -
        rts
; the thread: a char with a line, only where the wall is bare. a = row
tcell   tay
        lda rowlo,y
        sta ptr
        sta ptr3
        lda rowhi,y
        clc
        adc #>(SCREEN-ATTR)
        sta ptr+1
        adc #$d8->SCREEN
        sta ptr3+1
        lda lv_ring
        clc
        adc #48
        sta tmp
        ldy tcol
        lda (ptr),y
        rts
tput    jsr tcell
        bne +
        lda tmp
        sta (ptr),y
        lda #0
        sta (ptr3),y
+       rts
terase  jsr tcell
        cmp tmp
        bne +
        lda #0
        sta (ptr),y
+       rts
unthread
        ldy #8
-       tya
        pha
        jsr terase
        pla
        tay
        iny
        cpy #23
        bne -
        rts
; object x has been in the cloud
dizzy   lda #5
        sta os,x
        lda #170
        sta ot,x
        lda #4
        jsr startsfx
        lda #1                  ; 100 points
        ldy #3
        jmp score

; ---------------------------------------------------------------- the other one, on the floor: dead still, then it dashes
; os 1 still, 2 dashes, 5 curled up
dasher  ldx #1
        lda os+1
        cmp #5
        bne +
        dec ot+1
        bne .dr
        lda #1
        sta os+1
        lda #60
        sta ot+1
.dr     rts
+       jsr ingas
        bcs dizzy
        jsr dist
        lda tmp
        cmp #15
        bcs +
        lda tmp2
        cmp #13
        bcs +
        inc ouch
+       lda os+1
        cmp #2
        beq .dash
        lda bark                ; a bark makes it run away
        cmp #17
        bne +
        lda tmp
        cmp #80
        bcs +
        lda tmp2
        cmp #30
        bcs +
        lda ox+1
        cmp xl
        lda oxh+1
        sbc xh
        bcc .dleft
        bcs .dright
+       dec ot+1
        bne .dr
        lda ox+1                ; at him
        cmp xl
        lda oxh+1
        sbc xh
        bcc .dright
.dleft  lda #2
        bne +
.dright lda #0
+       sta od+1
        lda clock
        and #15
        adc #18
        sta ot+1
        inc os+1
        lda #8
        jmp startsfx
.dash   lda #3
        jsr movex
        lda oxh+1
        bmi .wall0
        beq +
        lda ox+1
        cmp #<296
        bcc +
        lda #<296
        sta ox+1
        bne .halt
.wall0  lda #0
        sta ox+1
        sta oxh+1
        beq .halt
+       dec ot+1
        beq .halt
        rts
.halt   lda #1
        sta os+1
        lda clock
        and #63
        adc #65
        sta ot+1
        rts

; ---------------------------------------------------------------- mice come out of the hole until the basket stands in front of it
; os 0 none, 1 runs, 2 stunned, 3 knocked out
HOLE    = 164
cmice   lda os+4
        cmp #3
        beq .each
        lda clock
        and #1
        bne .each
        dec mt
        bne .each
        inc mt                  ; try again in the next frame when it cannot be now
        ldx #2
        lda os+2
        beq +
        inx
        lda os+3
        bne .each
+       lda yl
        cmp #130
        bcc +
        lda #HOLE               ; not in his face
        ldy #40
        jsr near
        bcc .each
+       lda #200
        sta mt
        lda #HOLE
        sta ox,x
        lda #0
        sta oxh,x
        inc os,x
        lda mdirn
        sta od,x
        eor #2
        sta mdirn
.each   ldx #3
.m      jsr mouse
        dex
        cpx #2
        bcs .m
        rts
mouse   lda os,x
        beq .mr
        cmp #3
        bne +
        dec ot,x
        bne .mr
        lda #0
        sta os,x
.mr     rts
+       jsr ingas
        bcc +
        lda #3
        sta os,x
        lda #45
        sta ot,x
        jmp .points
+       jsr dist
        lda bark
        cmp #17
        bne +
        lda tmp
        cmp #72
        bcs +
        lda tmp2
        cmp #20
        bcs +
        lda #2
        sta os,x
        lda #110
        sta ot,x
+       lda tmp
        cmp #16
        bcs .away
        lda tmp2
        cmp #14
        bcs .away
        lda os,x
        cmp #2
        beq +
        inc ouch
        bne .away
+       lda #0                  ; caught
        sta os,x
        lda #3
        jsr startsfx
.points lda ncaught             ; they keep coming: only the first six give points
        cmp #6
        bcs .mr
        inc ncaught
        lda #3
        ldy #3
        jmp score
.away   lda os,x
        cmp #2
        bne +
        lda clock
        and #1
        bne .mr
        dec ot,x
        bne .mr
        dec os,x
        rts
+       lda oacc,x
        clc
        adc #190
        sta oacc,x
        bcc .mr2
        lda #1
        jsr movex
        lda od,x
        bne .ml
        lda oxh,x
        beq .mr2
        lda ox,x
        cmp #<290
        bcc .mr2
        lda #2
        sta od,x
        rts
.ml     lda oxh,x
        bne .mr2
        lda ox,x
        cmp #4
        bcs .mr2
        lda #0
        sta od,x
.mr2    rts

; ---------------------------------------------------------------- the laundry basket: push it off the tower and along the floor to the hole
; os 0 on the tower, 1 falls, 2 on the floor, 3 in front of the hole
basket  ldx #4
        lda os+4
        cmp #3
        beq .mr2
        cmp #1
        bne +
        jmp .bfalls
+       jsr dist
        lda tmp2
        cmp #12
        bcs .bcheck
        lda tmp                 ; at its side?
        cmp #21
        bcs .bcheck
        cmp #9
        bcc .bcheck
        lda ox+4
        cmp xl
        lda oxh+4
        sbc xh
        bcc .bleft
        lda joy
        and #8
        beq .bcheck
        lda xl
        clc
        adc #21
        sta ox+4
        lda xh
        adc #0
        sta oxh+4
        beq .bcheck
        lda ox+4                ; not into the corner
        cmp #<272
        bcc .bcheck
        lda #<272
        bne .bset
.bleft  lda joy
        and #4
        beq .bcheck
        sec
        lda xl
        sbc #21
        sta ox+4
        lda xh
        sbc #0
        sta oxh+4
        bmi +
        bne .bcheck
        ldy #24                 ; on the tower not so far that he cannot get behind it
        lda os+4
        bne +++
        ldy #40
+++     tya
        cmp ox+4
        bcc .bcheck
        bcs ++
+       lda #0
        sta oxh+4
        lda #24
++
.bset   sta ox+4
.bcheck lda os+4
        bne .bhole
        lda ox+4
        cmp #78
        bcc .br
        lda #1
        sta os+4
        sta bvy
.br     rts
.bfalls lda clock
        and #3
        bne +
        lda bvy
        cmp #5
        bcs +
        inc bvy
+       lda ox+4
        cmp #90
        bcs +
        inc ox+4
+       lda oy+4
        clc
        adc bvy
        sta oy+4
        cmp #163
        bcc .br
        lda #163
        sta oy+4
        inc os+4
        lda #10
        jmp startsfx
.bhole  lda oxh+4
        bne .br
        lda ox+4
        sec
        sbc #HOLE-4
        cmp #9
        bcs .br
        lda #HOLE
        sta ox+4
        inc os+4
        lda #3
        jsr startsfx
        lda #5                  ; 500 points
        ldy #3
        jsr score
        jmp found

; ---------------------------------------------------------------- the bonus room: eight seconds in the drum
LMID    = 148                   ; middle of the drum - 12
LTOP    = 102
godrum  lda #1
        sta used
        ldy #P_BONUS
        jsr room
        lda #LMID
        sta xl
        sta okx
        lda #160
        sta yl
        sta oky
        lda #0
        sta vyf
        sta vyl
        sta nth
        sta gas
        sta rid
        sta gph
        sta ang
        lda #9
        sta gwt
        lda #8
        sta csec
        lda #50
        sta cfrm
        ldx th_r                ; the two chars of a diamond
        lda rowlo,x
        sta ptr
        lda rowhi,x
        clc
        adc #>(SCREEN-ATTR)
        sta ptr+1
        ldy th_c
        lda (ptr),y
        sta gc1
        iny
        lda (ptr),y
        sta gc2
        lda #7
        jsr startsfx
        jmp digit
gc2     !byte 0

indrum  lda csec
        cmp #255
        bne +
        jmp .whirls
+       jsr things
        lda nth
        cmp th_n
        beq .time
        dec cfrm
        bne .goes
        lda #50
        sta cfrm
        dec csec
        beq .time
        lda #8
        jsr startsfx
        jsr digit
        jmp .goes
.time   lda #0
        sta csec
        jsr digit
        lda #255
        sta csec
        lda #60
        sta whirl
        lda #0
        sta rid
        lda #10
        jmp startsfx
.goes   dec gwt
        bne +
        lda #9
        sta gwt
        jsr turngems
+       lda clock               ; one and a quarter steps of 256 in a frame
        and #3
        bne +
        inc ang
+       inc ang
        jsr lifters
        lda rid
        ora ground
        beq .check
        lda rid                 ; the drum takes him along
        bne .check
        lda clock
        and #3
        beq .check
        dec xl
        jsr solid
        bcc .check
        inc xl
.check  jsr solid
        bcs +
        lda xl
        sta okx
        lda yl
        sta oky
        rts
+       lda okx
        sta xl
        lda oky
        sta yl
        lda #0
        sta vyf
        sta vyl
        sta rid
        rts

; three lifters go round; x = 148 - 60 sin, top = 102 + 60 cos
lifters ldx #2
.l      txa
        pha
        lda lx,x
        sta lold
        lda l_a,x
        clc
        adc ang
        pha
        jsr wave
        sta tmp
        lda #LMID
        sec
        sbc tmp
        sta lx,x
        pla
        clc
        adc #64
        jsr wave
        clc
        adc #LTOP
        sta ly,x
        inx                     ; is he on this one?
        cpx rid
        beq .on
        dex
        lda rid
        ora ground
        bne .ln
        lda vyl
        bmi .ln
        lda ly,x
        cmp #72
        bcc .ln
        clc
        adc #6
        cmp oldfeet             ; was above it
        bcc .ln
        lda yl
        clc
        adc #23
        cmp ly,x                ; and is not now
        bcc .ln
        lda lx,x
        ldy #18
        jsr near
        bcs .ln
        inx
        stx rid
        dex
        jmp .stands
.on     dex
        lda vyl                 ; jumped off, or walked off?
        bne .off
        lda ly,x
        cmp #72                 ; too steep: he tumbles down
        bcc .off
        lda lx,x
        sec
        sbc lold
        clc
        adc xl
        sta xl
        lda lx,x
        ldy #19
        jsr near
        bcs .off
.stands lda ly,x
        sec
        sbc #21
        sta yl
        lda #0
        sta yf
        sta vyf
        sta vyl
        lda #1
        sta ground
        bne .ln
.off    lda #0
        sta rid
.ln     pla
        tax
        dex
        bmi +
        jmp .l
+       rts
l_a     !byte 0,85,171
lold    !byte 0
; a = 60 sin a, a full turn is 256
wave    cmp #128
        bcs .neg
        cmp #65
        bcc +
        eor #127
        adc #0                  ; 128 - a
+       tay
        lda sine,y
        rts
.neg    sec
        sbc #128
        jsr wave
        eor #$ff
        clc
        adc #1
        rts
sine    !for i,0,64 { !byte int(60.0*sin(float(i)*3.14159265/128.0)+0.5) }

; ten diamonds of the outer ring one place on
turngems
        ldx #9
-       lda th,x
        bne +
        jsr gcell
        lda #0
        sta (ptr),y
        iny
        sta (ptr),y
+       dex
        bpl -
        inc gph
        ldx #9
-       txa
        asl
        clc
        adc gph
--      cmp #20
        bcc +
        sbc #20
        bcs --
+       tay
        lda g_c,y
        sta th_c,x
        lda g_r,y
        sta th_r,x
        lda th,x
        bne +
        jsr gcell
        lda gc1
        sta (ptr),y
        lda g_k,x
        sta (ptr3),y
        iny
        sta (ptr3),y
        lda gc2
        sta (ptr),y
+       dex
        bpl -
        lda gph
        cmp #20
        bcc +
        lda #0
        sta gph
+       rts
gcell   ldy th_r,x
        lda rowlo,y
        sta ptr
        sta ptr3
        lda rowhi,y
        clc
        adc #>(SCREEN-ATTR)
        sta ptr+1
        adc #$d8->SCREEN
        sta ptr3+1
        ldy th_c,x
        rts
g_k     !byte 14,10,14,10,14,10,14,10,14,10

; time is up: round and round, and out
.whirls dec whirl
        beq .out
        lda ang
        clc
        adc #7
        sta ang
        jsr lifters
        lda ang
        jsr wave
        sta tmp
        lda #LMID
        sec
        sbc tmp
        sta xl
        lda ang
        clc
        adc #64
        jsr wave
        clc
        adc #90
        sta yl
        lda #0
        sta vyf
        sta vyl
        sta ground
        lda whirl
        and #15
        bne +
        lda #8
        jsr startsfx
+       rts
.out    ldy #P_ROOM
        jsr room
        ldx nitems              ; what he had taken is still gone
        dex
-       lda taken,x
        beq +
        jsr erase
+       dex
        bpl -
        ldx #13                 ; and the diamonds do not count here
        lda #0
-       sta th,x
        dex
        bpl -
        sta gas
        sta wst
        lda #IDLE
        sta wt
        lda #1
        jsr window
        lda #56
        sta xl
        lda #130
        sta yl
        jsr leap
        lda #42
        sta push
        lda #80
        sta safe
        lda #7
        jmp startsfx

; ---------------------------------------------------------------- sprites, after draw
cdraw   lda lv_kind
        cmp #9
        bne +
        jmp .dsauna
+       cmp #10
        bne .dlaun
        lda #%01011110          ; the three lifters
        sta s7_mc
        lda #15
        sta $d029
        sta $d02a
        sta $d02b
        lda #0
        sta pxh
        ldx #2
-       lda lx,x
        sta px
        lda ly,x
        clc
        adc #50
        sta py
        inx
        inx
        lda #F_LIFTER
        jsr spr
        dex
        dex
        dex
        bpl -
        rts
.dlaun  lda #%11110010
        sta s7_mc
        lda #0
        sta $d029
        sta $d02a
        lda #11
        sta $d02b
        sta $d02c
        lda #6
        sta s7_col
        ldx #0                  ; the spider on its thread
        jsr place
        lda os
        cmp #5
        bne +
        lda ot                  ; wakes up soon
        jsr .blink
        beq .d1
        lda #F_SPDEAD
        bne ++
+       cmp #4
        beq +++                 ; quite still
        lda clock
        ldy os
        cpy #2
        beq +
        lsr
        lsr
+       lsr
        and #1
        bpl +
+++     lda #0
+       clc
        adc #F_SPHANG
++      ldx #2
        jsr spr
.d1     ldx #1                  ; the one on the floor
        jsr place
        lda os+1
        cmp #5
        bne +
        lda ot+1
        jsr .blink
        beq .d2
        lda #F_SPDEAD
        bne ++
+       cmp #2
        lda #0
        bcc +
        lda clock
        lsr
        and #1
+       clc
        adc od+1
        adc #F_SPRUN
++      ldx #3
        jsr spr
.d2     ldx #3                  ; mice, only their coloured half
.dm     lda os,x
        beq .dmn
        jsr place
        lda os,x
        cmp #3
        bne +
        lda #F_MOUSEDEAD+1
        bne .dmo
+       cmp #2
        beq +
        lda clock
        lsr
        and #4
        bpl ++
+       lda clock               ; stunned: shakes
        and #2
        lsr
        adc px
        sta px
        lda #0
++      clc
        adc #F_MOUSE1+1
.dmo    adc od,x
        inx
        inx
        jsr spr
        dex
        dex
.dmn    dex
        cpx #2
        bcs .dm
        ldx #4                  ; the basket
        jsr place
        lda os+4
        bne +
        lda wst
        beq +
        lda clock
        and #2
        lsr
        adc px
        sta px
+       lda #F_BASKET
        ldx #7
        jmp spr
.blink  cmp #40                 ; zero = do not show it now
        bcs +
        and #4
        rts
+       lda #1
        rts

.dsauna lda #%01010010
        sta s7_mc
        lda #0
        sta $d02b
        lda #14
        sta $d02a
        lda #6
        sta $d02c
        lda #2
        sta s7_col
        lda #80                 ; the hand of the dial
        sta px
        lda #0
        sta pxh
        lda #42+50
        sta py
        lda heat
        lsr
        lsr
        lsr
        lsr
        clc
        adc #F_HAND
        ldx #7
        jsr spr
        lda wet                 ; drops fall from him
        beq +
        lda xl
        sta px
        lda xh
        sta pxh
        lda yl
        clc
        adc #50+5
        sta py
        lda clock
        lsr
        lsr
        and #1
        adc #F_DROPS
        ldx #5
        jsr spr
+       lda fx                  ; water jumps out of the bucket, a lot when he does; the leg uses the same sprite
        bne .nospl
        lda spl
        beq +
        lsr
        lsr
        lsr
        eor #3
        clc
        adc #F_SPLASH+2
        bne ++
+       lda clock
        and #63
        cmp #24
        bcs .nospl
        lsr
        lsr
        lsr
        cmp #2
        bcc +
        lda #0
+       clc
        adc #F_SPLASH
++      ldx #152
        stx px
        ldx #0
        stx pxh
        ldx #164-21+50
        stx py
        ldx #3
        jsr spr
.nospl  lda fs                  ; the foot
        cmp #3
        beq .dr2
        lda fx
        sta px
        lda #0
        sta pxh
        lda #FOOTY+50
        sta py
        lda fs
        cmp #1
        bne +
        lda clock
        lsr
        and #1
        bpl ++
+       lda #0
++      clc
        adc #F_FOOT
        ldx #4
        jsr spr
        lda fx
        beq .dr2
        sec
        sbc #24
        sta px
        lda #0
        sbc #0
        sta pxh
        lda #0
        sta $d02a
        lda #%01011010
        sta s7_mc
        lda #F_LEG
        ldx #3
        jmp spr
.dr2    rts

        !zone z_ylib {
        !source "src/ylib.asm"
        }
        !if * > $c000 { !error "too long: the basement" }
!warn "basement, first part ends at ", *

; the rest lives above the sprites that are put away: $c900, unpacked by cload. The loading picture uses that place too, but never at the same time
PART2   = $c900
        * = PART2
; ---------------------------------------------------------------- the sauna: the heat is the enemy, and it is worse higher up
heatup  lda gas                 ; NO FARTING: hotter, but the foot does not like it either
        cmp #50
        bne +
        lda heat
        clc
        adc #16
        jsr hotter
        lda #3
        sta fs
        lda #220
        sta ft
        lda #0
        sta fx
+       lda heat                ; the tune goes faster
        lsr
        lsr
        lsr
        lsr
        lsr
        sta tmp
        lsr
        clc
        adc tmp
        eor #$ff
        sec
        adc #20
        sta nstep
        lda wet
        beq +
        lda clock
        and #1
        beq +
        dec wet
+       lda yl
        lsr
        lsr
        lsr
        lsr
        lsr
        tax
        lda h_rate,x
        clc
        adc heatf
        sta heatf
        bcc .warm
        inc heat
        bne .warm
        inc ouch                ; too hot
        lda #150
        sta heat
.warm   lda heat
        cmp #205
        bcc .hx
        lda clock
        and #31
        bne .hx
        lda #8
        jmp startsfx
.hx     rts
h_rate  !byte 115,110,90,70,46,30,30
hotter  bcs +
        cmp #245
        bcc ++
+       lda #245
++      sta heat
        rts

; the benches get too hot under the paws of a dog that stands still
slats   lda ground
        cmp #1
        bne .cool
        lda xh
        bne .cool
        lda xl
        cmp #148
        bcs .cool
        lda yl
        clc
        adc #21
        lsr
        lsr
        lsr
        sta tmp2
        lda xl
        clc
        adc #12
        lsr
        lsr
        lsr
        cmp slc
        bne .new
        ldy tmp2
        cpy slr
        bne .new
        inc slt
        ldy slt
        cpy #32
        bne +
        lda #8+2
        jmp glow
+       cpy #80
        bcc .hx
        inc ouch
        jsr leap
.cool   lda #255
.new    pha
        lda slt
        cmp #32
        bcc +
        lda #8+7
        jsr glow
+       pla
        sta slc
        lda tmp2
        sta slr
        lda #0
        sta slt
        rts
glow    sta tmp                 ; three cells round slc in row slr
        ldy slr
        lda rowlo,y
        sta ptr
        sta ptr3
        lda rowhi,y
        sta ptr+1
        clc
        adc #$d8->ATTR
        sta ptr3+1
        ldy slc
        iny
        jsr .g
        dey
        jsr .g
        dey
        bmi +
.g      lda (ptr),y
        beq +
        lda tmp
        sta (ptr3),y
+       rts

; somebody's foot. It kicks when he comes near, and it cannot stand the smell
FOOTY   = 105
foot    lda fs
        beq .rests
        dec ft
        beq .fnext
        cmp #2
        bne .fr
        lda ft                  ; out, and back again
        cmp #7
        bcc +
        lda fx
        cmp #21
        bcs .kick
        adc #7
        sta fx
.kick   jsr .there
        bcs .fr
        lda push
        bne .fr
        lda #<-900
        sta vyf
        lda #>-900
        sta vyl
        lda #0
        sta ground
        lda #44
        sta push
        lda #4
        jmp startsfx
+       lda fx
        beq .fr
        sec
        sbc #3
        bcs +
        lda #0
+       sta fx
.fr     rts
.fnext  lda #0
        sta fx
        ldx fs
        lda f_next,x
        sta fs
        lda f_time,x
        sta ft
        rts
.rests  jsr .there
        bcs .fr
        inc fs
        lda #12
        sta ft
        rts
.there  lda yl                  ; on the middle bench, close to it? carry clear = yes
        cmp #82
        bcc .no
        cmp #106
        bcs .no
        lda #20
        ldy #48
        jmp near
.no     sec
        rts
f_next  !byte 0,2,4,0,0
f_time  !byte 0,14,40,1,1

; the bucket: as many dips as he likes, each cools him down all the way
bucket  lda spl
        beq +
        dec spl
+       lda ground
        beq +
        lda #0
        sta dipd
        rts
+       lda dipd                ; one dip each jump, or he would hop in it for ever
        bne .bx
        lda vyl
        bmi .bx
        beq .bx
        lda yl
        cmp #146
        bcc .bx
        lda #152
        ldy #10
        jsr near
        bcs .bx
        inc dipd
        lda #31
        sta spl
        lda #0
        sta heat
        sta heatf
        lda #250
        sta wet
        jsr leap
        lda #7
        jmp startsfx
.bx     rts

; a wet dog that shakes itself at the stove: steam, and it lifts him
STOVE   = 208
STC     = 25                    ; five columns, thirteen rows
STR     = 3
steam   lda sst
        bne .on2
        lda ground              ; the stones are hot
        cmp #1
        bne +
        lda yl
        cmp #17*8-21
        bne +
        lda #STOVE
        ldy #22
        jsr near
        bcs +
        lda wet                 ; water on hot stones
        bne .make
        inc ouch
        jsr leap
+       lda bark
        cmp #17
        bne .bx
        lda wet
        beq .bx
        lda yl
        cmp #95
        bcc .bx
        lda #STOVE
        ldy #66
        jsr near
        bcs .bx
.make   lda #0
        sta wet
        lda #230
        sta sst
        lda heat
        clc
        adc #50
        jsr hotter
        lda #15
        jsr startsfx
        ldx #0                  ; keeps what is behind it
.keep   jsr .cell
        lda (ptr),y
        sta sbuf,x
        lda (ptr3),y
        sta sbuf+65,x
        txa
        and #1
        clc
        adc lv_ring
        sta (ptr),y
        lda #1
        sta (ptr3),y
        inx
        cpx #65
        bne .keep
        rts
.on2    dec sst
        bne +
        ldx #0
-       jsr .cell
        lda sbuf,x
        sta (ptr),y
        lda sbuf+65,x
        sta (ptr3),y
        inx
        cpx #65
        bne -
        rts
+       lda clock
        and #15
        bne +
        lda sfx
        bne +
        lda #15
        jsr startsfx
+       lda clock
        and #1
        beq +
        jsr ringptr             ; it rolls upwards
        ldy #0
        lda (ptr),y
        pha
-       iny
        lda (ptr),y
        dey
        sta (ptr),y
        iny
        cpy #15
        bne -
        pla
        sta (ptr),y
+       lda #STOVE
        ldy #24
        jsr near
        bcs .sr
        lda #0
        sta ground
        sta vyf
        ldy yl
        cpy #26
        bcc +
        lda #$fe
+       sta vyl
.sr     rts
.cell   lda s_div,x             ; cell x of the column: row and column
        lsr
        lsr
        lsr
        clc
        adc #STR
        tay
        lda rowlo,y
        sta ptr
        sta ptr3
        lda rowhi,y
        clc
        adc #>(SCREEN-ATTR)
        sta ptr+1
        adc #$d8->SCREEN
        sta ptr3+1
        lda s_div,x
        and #7
        clc
        adc #STC
        tay
        rts
s_div   !for r,0,12 { !for c,0,4 { !byte r*8+c } }
sbuf    = $d000 - 130            ; 130 bytes

        !zone z_night {
        !source "src/night.asm"
        }
        !source "build/hot.inc"
        !source "build/drum.inc"
        !if * > sbuf { !error "too long: the basement, second part" }
!warn "basement, second part ends at ", *
