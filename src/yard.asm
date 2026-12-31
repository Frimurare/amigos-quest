; ---------------------------------------------------------------- the backyard by night, group 5. This part lives at OVL ($b000) and comes with the
; levels: tools/pack.py packs it, loadlevel unpacks it. lv_kind 4 the deer, 5 the apple tree, 6 the roof, 7 the bonus room in the chimney
        jmp yload               ; the group has been loaded
        jmp yleave              ; another group is about to be
        jmp yinit               ; a level or a life begins
        jmp yframe              ; every frame, when Amigo has moved
        jmp ydraw               ; every frame, after draw
        jmp night_init          ; the music here, instead of the usual
        jmp night

br_n    = LV+225                ; branches that break, four cells each
br_r    = LV+226
br_c    = LV+230
st_c    = LV+234                ; first of three chars with a big star, 0 = none
P_ROOF  = 4                     ; places in the list at PACKED
P_BONUS = 6
P_SPR   = 10

yload   lda #>YSPR
        ldx #>YSAVE
        jsr copy9
        lda #0                  ; the snow that was kept there is gone
        sta dug
        ldy #P_SPR
        lda #>YSPR
        jmp blob
yleave  lda #0
        sta $d029
        sta $d02b
        lda #>YSAVE
        ldx #>YSPR
        jmp copy9

yinit   lda #1
        sta door                ; a lost life unpacks the picture again
        sta mgone
        sta mgone+1
        lda nitems
        ldx lv_kind
        cpx #5
        bne +
        clc
        adc th_n                ; the apples must be eaten too
+       sta left
        ldx #y_end-y_vars-1
        lda #0
-       sta y_vars,x
        dex
        bpl -
        ldy lv_kind             ; the roof
        cpy #6
        bne +
        lda bfound+0            ; every bonus room once in a game, a lost life does not open it again
        beq +
        inc used
+
        lda lv_kind
        cmp #4
        bne .crows
        lda #8                  ; the deer, and the fox
        sta $d029
        sta $d02a
        sta $d02b
        sta $d02c
        lda #110
        sta dex_
        lda #200
        sta ot+2
        rts
.crows  lda #0
        sta $d029
        sta $d02b
        lda #15
        sta $d02a
        sta $d02c
        lda #120
        sta ot
        lda #250
        sta ot+1
        lda lv_kind
        cmp #6
        bne +
        inc os                  ; one of them guards the chimney from the beginning
        lda #250
        sta ox
        lda #34
        sta oy
        sta oy0
        sta ocool
        lda #4                  ; two purple bats
        sta $d02b
        sta $d02c
        ldx #2
-       lda #1
        sta os,x
        lda batx-1,x
        sta ox,x
        lda b_min-1,x
        sta oy0,x
        dex
        bne -
+       rts
batx    !byte 60,250

y_vars
dex_    !byte 0                 ; the deer: left end of its body, always under 256
ddir    !byte 0                 ; 0 right, 2 left
dacc    !byte 0
dwait   !byte 0                 ; frames it stands still
dbolt   !byte 0                 ; frames it runs, somebody farted
dstep   !byte 0                 ; how it moved in this frame
riding  !byte 0
ouch    !byte 0
ox      !byte 0,0,0             ; two crows, and the fox
oxh     !byte 0,0,0
oy      !byte 0,0,0
od      !byte 0,0,0             ; 0 right, 2 left
os      !byte 0,0,0             ; 0 not here, 1 flies past, 2 hangs in the air and cries, 3 dives, 4 up again, 5 dizzy
ot      !byte 0,0,0
oy0     !byte 0,0,0
ocool   !byte 0,0,0
oacc    !byte 0,0,0
ovisit  !byte 0
used    !byte 0                 ; been down the chimney
lid     !byte 0                 ; there is a lid of smoke on it
csec    !byte 0                 ; the bonus room: seconds and frames left, 255 = on the way up
cfrm    !byte 0
cx_     !byte 0
nth     !byte 0                 ; things taken
bst     !byte 0,0,0,0           ; branches: 0 whole, 1-127 weight on it, 128- gone
y_end

yframe  lda #0
        sta ouch
        jsr twinkle
        lda lv_kind
        cmp #4
        beq .deerlev
        cmp #5
        beq .treelev
        cmp #6
        beq .rooflev
        jmp bonus7
.deerlev
        jsr deer
        jsr grill
        jsr fox
        jmp .end
.treelev
        jsr things
        jsr twigs
        jsr crows
        jmp .end
.rooflev
        jsr bats
        jsr chimney
.end    lda ouch
        beq .r
        lda safe
        bne .r
        jmp hurt2               ; may start the level again: nothing after this
.r      rts

; the big stars twinkle, each in its own time: one of the three chars is changed in every frame
twinkle lda st_c
        beq .r
        lda clock
        and #3
        cmp #3
        beq .r
        tay                     ; which star
        clc
        adc st_c
        sta ptr
        lda #0
        ldx #3
-       asl ptr
        rol
        dex
        bne -
        adc #>CHARS
        sta ptr+1
        lda clock
        lsr
        lsr
        lsr
        clc
        adc st_o,y
        and #15
        tax
        lda st_seq,x            ; 0 = a dot, 24 = a cross, 48 = long rays
        clc
        adc st_a,y
        tax
        ldy #0
-       lda st_b,x
        sta (ptr),y
        inx
        iny
        cpy #8
        bne -
        rts
st_o    !byte 0,5,11
st_a    !byte 0,8,16
st_seq  !byte 24,24,24,48,24,24,24,0,0,24,24,48,48,24,0,24
st_b    !byte 0,0,0,0,$10,0,0,0,  0,0,0,$08,0,0,0,0,  0,0,0,$20,0,0,0,0
        !byte 0,0,0,$10,$38,$10,0,0,  0,0,$08,$1c,$08,0,0,0,  0,0,$20,$70,$20,0,0,0
        !byte 0,0,$10,$10,$7c,$10,$10,0,  0,$08,$08,$3e,$08,$08,0,0,  0,$20,$20,$f8,$20,$20,0,0

; ---------------------------------------------------------------- the deer walks between the grill and the apple tree, Amigo can ride on it
DBACK   = 163                   ; line of its back
DMIN    = 50
DMAX    = 200
deer    lda #0
        sta dstep
        lda gas                 ; a fart: it bolts
        beq .nofart
        lda dbolt
        bne .nofart
        lda gasy
        cmp #112
        bcc .nofart
        lda gasx
        clc
        adc #24
        tay
        lda gasx+1
        adc #0
        bne .nofart
        tya
        sec
        sbc dex_
        bcc .nofart
        cmp #72
        bcs .nofart
        lda #150
        sta dbolt
        lda #0
        sta dwait
        lda #8
        jsr startsfx
.nofart lda dbolt
        beq +
        dec dbolt
+       lda dwait
        beq .walks
        dec dwait
        bne .ride
        lda ddir                ; turns round
        eor #2
        sta ddir
        jmp .ride
.walks  jsr .one
        lda dbolt
        beq .ride
        jsr .one
        jsr .one
.ride   lda riding
        beq .notyet
        lda yl
        cmp #DBACK-21
        bne .off
        lda ground
        bne .off
        jsr .over
        bcs .off
        lda dstep               ; goes along
        beq .on
        bmi .goleft
        clc
        adc xl
        sta xl
        bcc .on
        inc xh
        bne .on
.goleft clc
        adc xl
        sta xl
        bcs .on
        dec xh
.on     lda #1
        sta ground
        rts
.off    lda #0
        sta riding
.nr     rts
.notyet lda ground
        bne .nr
        lda vyl
        bmi .nr
        lda oldfeet
        cmp #DBACK+1
        bcs .nr
        lda yl
        cmp #DBACK-21
        bcc .nr
        jsr .over
        bcs .nr
        lda #DBACK-21
        sta yl
        lda #0
        sta yf
        sta vyf
        sta vyl
        inc riding
        bne .on
.over   lda xl                  ; Amigo above its back? carry clear = yes
        clc
        adc #12
        tay
        lda xh
        adc #0
        bne .no
        tya
        sec
        sbc dex_
        bcc .no
        cmp #48
        rts
.no     sec
        rts
.one    lda dacc                ; three pixels in four frames
        clc
        adc #192
        sta dacc
        bcc .nr
        lda ddir
        bne .left
        inc dex_
        inc dstep
        lda dex_
        cmp #DMAX
        bcc .nr
        lda #140                ; eats apples
        bne .stop
.left   dec dex_
        dec dstep
        lda dex_
        cmp #DMIN
        bcs .nr
        lda #70
.stop   ldy dbolt
        beq +
        lda #1
+       sta dwait
        rts

; the grill is hot
grill   lda clock
        and #3
        bne ++
        lda clock
        lsr
        lsr
        tay
        ldx #3
-       iny
        tya
        and #3
        clc
        adc lv_ring
        sta SCREEN+17*40+1,x
        dex
        bpl -
++      lda ground
        beq .gr
        lda yl
        cmp #18*8-21
        bne .gr
        lda xh
        bne .gr
        lda xl
        cmp #40
        bcs .gr
        lda #<LEAPV
        sta vyf
        lda #>LEAPV
        sta vyl
        lda #0
        sta ground
        inc ouch
.gr     rts

; ---------------------------------------------------------------- the fox runs past now and then
FOXY    = 163
fox     ldx #2
        lda os+2
        bne .here
        lda ot+2
        beq +
        dec ot+2
.fr     rts
+       inc os+2
        lda #FOXY
        sta oy+2
        lda ovisit
        inc ovisit
        and #1
        asl
        sta od+2
        jsr edgex
        lda #8
        jmp startsfx
.here   cmp #5
        bne .runs
        dec ot+2                ; dizzy
        bne .fr
        lda #1
        sta os+2
        rts
.runs   lda oacc+2              ; faster than Amigo walks, slower than the cat
        clc
        adc #210
        sta oacc+2
        lda #1
        adc #0
        jsr movex
        bcc +
        lda #0                  ; gone, for a while
        sta os+2
        lda #220
        sta ot+2
        rts
+       jsr ingas
        bcc .bite
        lda #5
        sta os+2
        lda #170
        sta ot+2
        lda #4
        jsr startsfx
        lda #1                  ; 100 points
        ldy #3
        jmp score
.bite   jsr dist
        lda tmp
        cmp #15
        bcs .fr
        lda tmp2
        cmp #13
        bcs .fr
        inc ouch
        rts

; ---------------------------------------------------------------- two hooded crows
crows   ldx #1
.c      jsr crow
        dex
        bpl .c
        rts
; the roof: one crow, and two bats that flutter about and come to the height where Amigo is
bats    ldx #0
        jsr crow
        ldx #2
.b1     jsr bat
        dex
        bne .b1
        rts
bat     lda os,x
        cmp #5
        bne .flits
        dec ot,x
        beq .awake
        lda clock
        and #1
        beq .br
        lda oy,x
        cmp #160
        bcs .br
        inc oy,x
.br     rts
.awake  lda #1
        sta os,x
        rts
.flits  jsr ingas
        bcc .nodiz
        jmp dizzy
.nodiz  jsr dist
        lda tmp
        cmp #13
        bcs +
        lda tmp2
        cmp #12
        bcs +
        inc ouch
+       lda clock
        and #3
        bne .same
        lda oy0,x               ; higher or lower, but not outside its own part of the picture
        clc
        adc #10
        cmp yl
        bcs .bhigh
        lda oy0,x
        cmp b_max-1,x
        bcs .same
        inc oy0,x
        bne .same
.bhigh  lda oy0,x
        cmp b_min-1,x
        beq .same
        dec oy0,x
.same   txa                     ; zigzag
        asl
        asl
        asl
        adc clock
        lsr
        and #15
        tay
        lda oy0,x
        clc
        adc bob,y
        adc bob,y
        sta oy,x
        lda clock
        and #1
        clc
        adc #1
        jsr movex
        lda oxh,x
        bmi .right
        lsr
        lda ox,x
        ror
        cmp b_left-1,x
        bcc .right
        cmp b_right-1,x
        bcc .br
        lda #2
        bne +
.right  lda #0
+       sta od,x
        rts
b_min   !byte 26,92
b_max   !byte 46,140
b_left  !byte 6,28
b_right !byte 76,146
dizzy   lda #5
        sta os,x
        lda #130
        sta ot,x
        lda #4
        jsr startsfx
        lda #1                  ; 100 points
        ldy #3
        jmp score
crow    lda ocool,x
        beq +
        dec ocool,x
+       lda os,x
        bne .cthere
        lda ot,x
        beq +
        dec ot,x
        rts
+       inc os,x                ; in from the side, at another height every time
        inc ovisit
        lda ovisit
        and #7
        tay
        lda c_h,y
        sta oy0,x
        sta oy,x
        lda ovisit
        and #1
        asl
        sta od,x
        jsr edgex
        lda #50
        sta ocool,x
        rts
.cthere jsr ingas
        bcc .notgas
        lda os,x
        cmp #5
        beq .notgas
        jmp dizzy
.notgas lda os,x
        cmp #5
        bne +
        lda clock               ; dizzy: sinks a little
        and #3
        bne .nosink
        lda oy,x
        cmp #160
        bcs .nosink
        inc oy,x
.nosink dec ot,x
        beq .awk
        rts
.awk    jmp .up
+       jsr dist
        lda bark                ; a bark frightens it away
        cmp #17
        bne .nobark
        lda tmp
        cmp #90
        bcs .nobark
        lda tmp2
        cmp #40
        bcs .nobark
        lda ox,x                ; away from Amigo
        cmp xl
        lda oxh,x
        sbc xh
        lda #0
        bcs +
        lda #2
+       sta od,x
        jmp .up
.nobark lda tmp                 ; close enough to peck?
        cmp #15
        bcs .nopeck
        lda tmp2
        cmp #12
        bcs .nopeck
        lda safe
        bne .nopeck
        inc ouch
        jmp .up
.nopeck lda os,x
        cmp #1
        beq .cruise
        cmp #2
        bne +
        jmp .hover
+       cmp #3
        bne +
        jmp .dive
+       lda clock               ; up again
        and #1
        beq .on1
        lda oy,x
        cmp oy0,x
        bcs +
        inc oy,x
        bne .on1
+       beq .level
        dec oy,x
        bne .on1
.level  lda #1
        sta os,x
.on1    lda oacc,x              ; one and a half pixels
        clc
        adc #128
        sta oacc,x
        lda #1
        adc #0
.fly    jsr movex
        bcs .gone
        txa                     ; the one that guards the chimney does not leave
        bne .cr
        lda lv_kind
        cmp #6
        bne .cr
        lda oxh,x
        beq +
        lda ox,x
        cmp #<290
        bcc .cr
        lda #2
        sta od,x
        rts
+       lda ox,x
        cmp #110
        bcs .cr
        lda #0
        sta od,x
.cr     rts
.gone   lda #0
        sta os,x
        lda clock
        and #127
        ora #40
        sta ot,x
        rts
.cruise lda clock               ; up and down a little
        lsr
        lsr
        lsr
        and #15
        tay
        lda oy0,x
        clc
        adc bob,y
        sta oy,x
        lda ocool,x
        ora safe
        bne .on1
        lda tmp
        cmp #64
        bcs .on1
        lda #2                  ; has seen him: a cry, and a moment to get away
        sta os,x
        lda #28
        sta ot,x
        lda #12
        jmp startsfx
.hover  dec ot,x
        bne .cr
        inc os,x
        lda yl
        sta ot,x                ; where he was when it began to dive
        lda ox,x
        cmp xl
        lda oxh,x
        sbc xh
        lda #0
        bcc +
        lda #2
+       sta od,x
        rts
.dive   lda oy,x
        cmp ot,x
        beq .up
        bcs .dup
        adc #2
        cmp ot,x
        bcc +
        lda ot,x
+       sta oy,x
        jmp .dx
.dup    sbc #2
        cmp ot,x
        bcs +
        lda ot,x
+       sta oy,x
.dx     lda #2
        jmp .fly
.up     lda #4
        sta os,x
        lda #150
        sta ocool,x
        rts
c_h     !byte 40,100,70,130,34,84,56,116

; ---------------------------------------------------------------- thin branches: they creak, then they break, and after a while there is a new one
CREAK   = 10
BREAK   = 42
twigs   ldx br_n
        dex
        bmi .bx
.b      lda bst,x
        bmi .bgone
        lda ground
        cmp #1
        bne .light
        lda yl
        clc
        adc #21
        lsr
        lsr
        lsr
        cmp br_r,x
        bne .light
        lda br_c,x              ; middle of Amigo over the four cells?
        asl
        asl
        sta tmp
        lda xh
        lsr
        lda xl
        ror
        clc
        adc #6+2
        sec
        sbc tmp
        cmp #20
        bcs .light
        inc bst,x
        lda bst,x
        cmp #BREAK
        bcs .breaks
        cmp #CREAK
        bcc .bn
        and #7
        bne .bn
        lda #9
        jsr startsfx
        jmp .bn
.light  lda bst,x
        beq .bn
        dec bst,x
        jmp .bn
.breaks lda #128
        sta bst,x
        lda #10
        jsr startsfx
        jsr swap4
        jmp .bn
.bgone  lda clock
        and #1
        bne .bn
        inc bst,x
        bne .bn
        jsr swap4               ; there again
.bn     dex
        bpl .b
.bx     rts
; the four cells and what is kept in twig change places
swap4   ldy br_r,x
        lda rowlo,y
        sta ptr
        sta ptr3
        lda rowhi,y
        sta ptr3+1
        clc
        adc #>(SCREEN-ATTR)
        sta ptr+1
        txa
        asl
        asl
        sta tmp                 ; place in twig
        lda br_c,x
        tay
        clc
        adc #4
        sta tmp2
        txa
        pha
        ldx tmp
-       lda (ptr3),y            ; attribute 1 = it is there now
        beq .back
        lda (ptr),y
        sta twig,x
        lda #0
        sta (ptr),y
        sta (ptr3),y
        beq +
.back   lda twig,x
        sta (ptr),y
        lda #1
        sta (ptr3),y
+       inx
        iny
        cpy tmp2
        bne -
        pla
        tax
        rts
twig    !fill 16,0

; ---------------------------------------------------------------- down the chimney
CHTOP   = 40                    ; line of its edge
chimney lda used
        bne .smokes
        lda ground
        bne .chr
        lda vyl
        bmi .chr
        lda xh
        bne .chr
        lda xl
        cmp #177
        bcc .chr
        cmp #200
        bcs .chr
        lda oldfeet
        cmp #CHTOP+1
        bcs .chr
        lda yl
        cmp #CHTOP-21+1
        bcc .chr
        inc used
        ldy #P_BONUS
        jsr room
        lda #148
        sta xl
        lda #18
        sta yl
        lda #0
        sta vyf
        sta vyl
        sta nth
        sta gas
        lda #8
        sta csec
        lda #50
        sta cfrm
        lda #7
        jsr startsfx
        jmp digit
.chr    rts
.smokes lda lid
        bne .puffs
        inc lid
        ldy #23                 ; a lid of smoke
-       lda #1
        sta ATTR+5*40,y
        ldx #1
        txa
        sta $d800+2*40,y
        sta $d800+3*40,y
        sta $d800+4*40,y
        lda lv_ring
        sta SCREEN+2*40,y
        sta SCREEN+4*40,y
        clc
        adc #1
        sta SCREEN+3*40,y
        iny
        cpy #27
        bne -
.puffs  lda clock               ; it smokes for good now
        and #1
        bne .chr
        jsr ringptr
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
        rts

bonus7  jsr things
        lda csec
        cmp #255
        beq .flies
        lda nth
        cmp th_n
        beq .time
        dec cfrm
        bne .chr
        lda #50
        sta cfrm
        dec csec
        beq .time
        lda #8
        jsr startsfx
        jmp digit
.time   lda #0
        sta csec
        jsr digit
        lda #255
        sta csec
        lda xl
        sta cx_
        lda #6
        jmp startsfx
.flies  lda cx_                 ; a puff of smoke, and up he goes
        sta xl
        lda #0
        sta vyf
        sta vyl
        sta ground
        lda #46
        sta gas
        lda xl
        sta gasx
        lda #0
        sta gasx+1
        lda yl
        clc
        adc #20
        sta gasy
        lda yl
        sec
        sbc #5
        sta yl
        cmp #22
        bcc +
        rts
+
        ldy #P_ROOF
        jsr room
        ldx nitems              ; what he had taken is still gone
        dex
-       lda taken,x
        beq +
        jsr erase
+       dex
        bpl -                   ; chimney puts the lid of smoke on
        lda #188
        sta xl
        lda #18
        sta yl
        lda #0
        sta gas
        lda #80
        sta safe
        lda #7
        jmp startsfx

; ---------------------------------------------------------------- sprites, after draw
ydraw   lda lv_kind
        cmp #4
        bne +
        jmp .ddeer
+
        cmp #7
        bne .nodr
        jmp .dr
.nodr   cmp #6
        bne +
        lda #%01111010
        sta s7_mc
        ldx #2                  ; bats: one sprite each, 4 and 5
.dbat   lda os,x
        cmp #5
        bne ++
        jsr starsat
        lda #0
        beq +++
++      txa
        asl
        adc clock
        lsr
        lsr
        and #1
+++     clc
        adc #F_BAT
        pha
        jsr place
        pla
        inx
        inx
        inx
        jsr spr
        dex
        dex
        dex
        dex
        bne .dbat
        jmp .dc
+       ldx #1                  ; crows: black in 2 and 4, grey in 3 and 5
.dc     lda os,x
        beq .dn
        cmp #5
        bne +
        lda ot,x                ; wakes up soon: blinks
        cmp #35
        bcs ++
        and #4
        bne .dn
++      jsr starsat
        lda #1
        bne .wing
+       cmp #3
        beq .glide
        lda clock
        ldy os,x
        cpy #2
        bne +
        asl                     ; flaps hard when it hangs still
+       lsr
        lsr
        and #3
        tay
        lda c_wing,y
        jmp .wing
.glide  lda #0
.wing   asl
        asl
        adc od,x
        adc #F_CROW
        sta tmp2_
        jsr place
        txa
        pha
        asl
        adc #2
        tax
        lda tmp2_
        jsr spr
        inx
        inc tmp2_
        lda tmp2_
        jsr spr
        pla
        tax
.dn     dex
        bpl .dc
.dr     rts
c_wing  !byte 0,1,2,1
tmp2_   !byte 0
.ddeer  lda #%01111110          ; everything but the stars in many colours
        sta s7_mc
        lda #0
        sta pxh
        lda dex_
        sta px
        lda #DBACK+50
        sta py
        lda dwait               ; legs
        beq +
        lda #2
        bne ++
+       lda clock
        ldy dbolt
        beq +
        asl
+       lsr
        lsr
        and #6
++      ldy ddir
        beq +
        ora #8
+       clc
        adc #F_DEER
        ldx #2
        jsr spr
        sta tmp
        lda s_ptr+2
        clc
        adc #1
        pha
        lda px
        clc
        adc #24
        sta px
        bcc +
        inc pxh
+       pla
        inx
        jsr spr
        ; the head: up, or down at the apples
        lda #0
        sta pxh
        lda dwait
        beq .up1
        lda ddir
        bne .up1
        lda dwait
        cmp #12
        bcc .up1
        lda clock               ; chews
        and #16
        lsr
        lsr
        lsr
        lsr
        adc #DBACK+50
        sta py
        lda dex_
        clc
        adc #38
        sta px
        bcc +
        inc pxh
+       lda #F_DEEREAT
        bne .head
.up1    lda #DBACK+50-17
        sta py
        lda ddir
        bne .hl
        lda dex_
        clc
        adc #36
        sta px
        bcc +
        inc pxh
+       lda #F_DEERHEAD
        bne .head
.hl     lda dex_
        sec
        sbc #12
        sta px
        lda #F_DEERHEAD+1
.head   inx
        jsr spr
        lda os+2                ; the fox, only its coloured half
        beq .dr2
        ldx #2
        cmp #5
        bne +
        lda ot+2
        cmp #40
        bcs ++
        and #4
        bne .dr2
++      jsr starsat
        lda #0
        beq .ff
+       lda clock
        and #4
.ff     clc
        adc #F_FOX1+1
        adc od+2
        pha
        jsr place
        pla
        ldx #5
        jmp spr
.dr2    rts

DIGCOL  = 18
        !zone z_ylib {
        !source "src/ylib.asm"
        }

        !zone z_night {
        !source "src/night.asm"
        !source "build/night.inc"
        }
