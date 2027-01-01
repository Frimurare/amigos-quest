; ---------------------------------------------------------------- the living room, group 8. Assembled by itself for OVL ($b000), like src/bed.asm.
; lv_kind 13 the living room: rats out of the fireplace, the sofa is a trampoline. 14 the last bonus room: the moon on the television.
; Pictures tools/living.py, sprites tools/livspr.py, tune src/waltz.asm
        !to "build/liv.bin", plain
        !source "build/livmain.inc"
        !source "build/liv_frames.inc"
px      = $30
pxh     = $31
py      = $32
DIGCOL  = 36
FLOORY  = 163
NFLOW   = 4                     ; these three as in tools/living.py
TVC     = 30
TVR     = 9
        * = OVL
        jmp vload
        jmp vleave
        jmp vinit
        jmp vframe
        jmp vdraw
        jmp vminit
        jmp vmusic

P_ROOM  = 0                     ; places in the list at PACKED
P_MOON  = 2
P_PAWS  = 8
P_SPR   = 6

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
vminit  lda #0                  ; the usual tune, a waltz on the moon
        sta onmoon
pawson  ldy #P_PAWS
        jmp piniy
vmusic  lda onmoon
        bne +
        jmp music2
+       jmp waltz
onmoon  !byte 0

NRATS   = 6                     ; they come one after the other, two at a time
vinit   lda #1
        sta door                ; a lost life unpacks the picture again
        sta mgone
        sta mgone+1
        ldx #v_end-v_vars-1
        lda #0
-       sta v_vars,x
        dex
        bpl -
        lda bfound+3            ; every bonus room once in a game, a lost life does not open it again
        beq +
        inc used
+
        lda nitems
        clc
        adc #NRATS
        sta left
        lda #NRATS
        sta tocome
        lda #60
        sta rt
        lda #200
        sta tvt
        lda #150
        sta et
        lda #2
        sta pgr
        ldx #NFLOW-1
-       lda f_first,x
        sta ft,x
        lda f_open,x
        sta fo,x
        dex
        bpl -
; what the program has to put into a new picture
fresh   ldx #NFLOW-1
-       jsr drawfl
        dex
        bpl -
        jmp drawtv
f_first !byte 200,120,160,80
f_open  !byte 1,0,1,0

v_vars
ouch    !byte 0
ox      !fill 3,0               ; two rats and the ember
oxh     !fill 3,0
oy      !fill 3,0
oyf     !fill 3,0
ovf     !fill 3,0               ; their speed up and down
ovl     !fill 3,0
od      !fill 3,0               ; 0 right, 2 left
os      !fill 3,0               ; 0 gone, 1 here, 2 dead. The ember: 1 flies, 2 lies there
og      !fill 3,0               ; stands on something
ot      !fill 3,0               ; dizzy, frames left
tocome  !byte 0
rt      !byte 0
et      !byte 0
pgr     !byte 0                 ; ground in the frame before
bnc     !byte 0                 ; how many times he has bounced
tvc     !byte 0                 ; channel: 0 nothing but snow, 1 a fish, 2 the moon
tvt     !byte 0
fo      !fill NFLOW,0           ; flowers: open, frames left
ft      !fill NFLOW,0
used    !byte 0                 ; been on the moon
csec    !byte 0
cfrm    !byte 0
nth     !byte 0
rnd     !byte 0
v_end

vframe  lda #0
        sta ouch
        lda lv_kind
        cmp #14
        bne +
        jmp inmoon
+       jsr sofa
        jsr tv
        jsr flowers
        jsr fire
        jsr ember
        jsr rats
        lda ground
        sta pgr
        lda won
        bne .r
        lda used                ; into the television?
        ora ground
        bne .nomoon
        lda tvc
        cmp #2
        bne .nomoon
        lda yl
        cmp #66
        bcc .nomoon
        cmp #106
        bcs .nomoon
        jsr half
        cmp #(TVC*8+6)/2
        bcc .nomoon
        cmp #(TVC*8+42)/2
        bcs .nomoon
        jmp gomoon
.nomoon lda ouch
        beq .r
        lda safe
        bne .r
        jmp hurt2               ; may start the level again: nothing after this
.r      rts

half    lda xh                  ; the middle of Amigo, in half pixels
        lsr
        lda xl
        ror
        clc
        adc #6
        rts
; a number out of the hat
hat     lda rnd
        asl
        bcc +
        eor #$1d
+       eor clock
        adc #7
        sta rnd
        rts

; ---------------------------------------------------------------- the sofa: hold up when he comes down and he goes higher every time
SEATY   = 18*8-21
sofa    lda ground
        beq .rs
        lda pgr
        bne .rs
        lda yl
        cmp #SEATY
        bne .calm
        lda xh
        bne .calm
        lda xl
        cmp #76
        bcc .calm
        cmp #142
        bcs .calm
        ldx #1                  ; a rat there? It flies
-       lda os,x
        cmp #1
        bne +
        lda oy,x
        cmp #SEATY
        bne +
        jsr killrat
        lda #>-1500
        sta ovl,x
+       dex
        bpl -
        lda joy
        and #1
        beq .calm
        ldx bnc
        cpx #3
        bcs +
        inc bnc
+       lda b_lo,x
        sta vyf
        lda b_hi,x
        sta vyl
        lda #0
        sta ground
        lda #2
        jmp startsfx
.calm   lda #0
        sta bnc
.rs     rts
b_lo    !byte <-1380,<-1520,<-1650,<-1750
b_hi    !byte >-1380,>-1520,>-1650,>-1750

; ---------------------------------------------------------------- the television changes channel by itself, and when he steps on the remote control
TABLEY  = 19*8-21
tv      lda ground
        beq .notrod
        lda pgr
        bne .notrod
        lda yl
        cmp #TABLEY
        bne .notrod
        jsr half
        cmp #88
        bcc .notrod
        cmp #104
        bcs .notrod
        lda #8
        jsr startsfx
        jmp .zap
.notrod dec tvt
        beq .zap
        lda tvc                 ; snow flickers
        bne .rt
        lda clock
        and #3
        bne .rt
        jmp drawtv
.rt     rts
.zap    lda #200
        sta tvt
        inc tvc
        lda tvc
        cmp #3
        bcc +
        lda #0
        sta tvc
+
drawtv  lda #<(SCREEN+TVR*40+TVC)
        sta ptr
        sta ptr3
        lda #>(SCREEN+TVR*40+TVC)
        sta ptr+1
        lda #>($d800+TVR*40+TVC)
        sta ptr3+1
        lda #6
        sta tmp                 ; rows
        lda clock
        lsr
        lsr
        sta tmp2
        ldx #0
        lda tvc
        cmp #2
        bcc .row
        ldx #tvm_c-tvf_c
.row    ldy #0
.cell   lda tvc
        beq .snow
        lda tvf_c,x
        sta (ptr),y
        lda tvf_k,x
        sta (ptr3),y
        inx
.next   iny
        cpy #6
        bne .cell
        inc tmp2
        clc
        lda ptr
        adc #40
        sta ptr
        sta ptr3
        bcc +
        inc ptr+1
        inc ptr3+1
+       dec tmp
        bne .row
        rts
.snow   tya                     ; two chars, the other way round every fourth frame
        eor tmp2
        and #1
        tax
        lda tvn_c,x
        sta (ptr),y
        lda tvn_k,x
        sta (ptr3),y
        jmp .next

; ---------------------------------------------------------------- the flowers of the painted tree open and close. He can stand on an open one
OPENT   = 230
SHUTT   = 110
flowers ldx #NFLOW-1
.f      lda ft,x
        beq .turn
        lda clock
        and #1
        bne .fn
        dec ft,x
        lda ft,x
        cmp #20                 ; trembles before it closes
        bcs .fn
        lda fo,x
        beq .fn
        lda ft,x
        and #3
        cmp #2
        beq .shake
        and #3
        bne .fn
        jsr drawfl
        jmp .fn
.shake  lda #0
        jsr drawas
        jmp .fn
.turn   lda fo,x
        eor #1
        sta fo,x
        beq +
        lda #OPENT/2
        bne ++
+       lda #SHUTT/2
++      sta ft,x
        jsr drawfl
.fn     dex
        bpl .f
        rts
; flower x as it is, and what he can stand on
drawfl  ldy fl_row,x
        lda rowlo,y
        sta ptr
        lda rowhi,y
        sta ptr+1
        ldy fl_col,x
        lda fo,x
        sta (ptr),y
        iny
        sta (ptr),y
; flower x looks open (a = 1) or shut
drawas  eor #1
        asl
        asl
        sta tmp                 ; the two pictures lie behind one another
        ldy fl_row,x
        lda rowlo,y
        sta ptr
        lda rowhi,y
        clc
        adc #>(SCREEN-ATTR)
        sta ptr+1
        ldy fl_col,x
        stx tmp2
        ldx tmp
        lda flo_c,x
        sta (ptr),y
        iny
        lda flo_c+1,x
        sta (ptr),y
        tya
        clc
        adc #39
        tay
        lda flo_c+2,x
        sta (ptr),y
        iny
        lda flo_c+3,x
        sta (ptr),y
        ldx tmp2
        rts

; ---------------------------------------------------------------- the fire: two pictures, the right half shows the other one
FIRE    = SCREEN+20*40+2
fire    lda clock
        and #7
        bne .rf
        lda clock
        lsr
        and #4
        tax
        ldy #0
        jsr .half
        txa
        eor #4
        tax
        ldy #2
.half   lda fia_c,x
        sta FIRE,y
        lda fia_c+1,x
        sta FIRE+1,y
        lda fia_c+2,x
        sta FIRE+40,y
        lda fia_c+3,x
        sta FIRE+41,y
.rf     rts

; ---------------------------------------------------------------- object x falls: a = feet line before
GR      = 56
drop    lda oy,x
        clc
        adc #21
        pha
        clc
        lda ovf,x
        adc #GR
        sta ovf,x
        bcc +
        inc ovl,x
+       lda ovl,x
        bmi +
        cmp #5
        bcc +
        lda #5
        sta ovl,x
        lda #0
        sta ovf,x
+       clc
        lda oyf,x
        adc ovf,x
        sta oyf,x
        lda oy,x
        adc ovl,x
        sta oy,x
        pla
        rts
; what is under the feet of object x: 0 nothing
ounder  lda xl
        pha
        lda xh
        pha
        lda ox,x
        sta xl
        lda oxh,x
        sta xh
        lda oy,x
        clc
        adc #21
        jsr under
        sta tmp2
        pla
        sta xh
        pla
        sta xl
        lda tmp2
        rts

; ---------------------------------------------------------------- now and then the fire spits out an ember
ember   ldx #2
        lda os+2
        bne .burns
        lda clock
        and #1
        bne .re
        dec et
        beq .spit
        lda et
        cmp #12                 ; it crackles first
        bne .re
        lda #10
        jmp startsfx
.spit   lda #1
        sta os+2
        lda #40
        sta ox+2
        lda #0
        sta oxh+2
        sta ovf+2
        lda #146
        sta oy+2
        jsr hat
        and #1
        clc
        adc #<-5
        sta ovl+2
        rts
.burns  cmp #2
        beq .lies
        jsr drop
        lda #1
        ldy #0
        sty od+2
        jsr movex
        lda oy+2
        cmp #FLOORY
        bcc .hot
        lda #FLOORY
        sta oy+2
        lda #2
        sta os+2
        lda #130
        sta ot+2
        bne .hot
.lies   dec ot+2
        bne .hot
        lda #0
        sta os+2
        jsr hat
        and #63
        adc #110
        sta et
.re     rts
.hot    jsr dist
        lda tmp
        cmp #12
        bcs .re
        lda tmp2
        cmp #11
        bcs .re
        lda #1
        sta ouch
        rts

; ---------------------------------------------------------------- the rats
rats    lda rt
        beq +
        dec rt
        jmp .allr
+       lda tocome
        beq .allr
        ldx #1
-       lda os,x
        beq .new
        dex
        bpl -
        bmi .allr
.new    dec tocome
        lda #120
        sta rt
        lda #1
        sta os,x
        sta og,x
        lda #28
        sta ox,x
        lda #FLOORY
        sta oy,x
        lda #0
        sta oxh,x
        sta od,x
        sta ot,x
        sta ovf,x
        sta ovl,x
        sta oyf,x
.allr    ldx #1
-       lda os,x
        beq +
        jsr rat
+       dex
        bpl -
        rts

rat     cmp #2
        bne .lives
        jsr drop                ; dead: out of the picture
        lda oy,x
        cmp #190
        bcc +
        lda #0
        sta os,x
+       rts
.lives  lda ot,x
        beq .awake
        dec ot,x
        jmp .feet
.awake  lda clock               ; five pixels in four frames, the last ones three in two
        ldy tocome
        bne +
        asl
+       and #3
        cmp #1
        lda #1
        bcs +
        lda #2
+       jsr movex
        lda oxh,x               ; turns round at the walls
        beq .leftw
        bmi .tright
        lda ox,x
        cmp #<284
        bcc .jumps
        lda #2
        bne .wturn
.leftw  lda ox,x
        cmp #10
        bcs .jumps
.tright lda #0
        sta oxh,x
        lda #10
        sta ox,x
        lda #0
.wturn   sta od,x
.jumps  lda og,x
        beq .feet
        txa                     ; a leap now and then
        asl
        asl
        asl
        asl
        eor clock
        and #63
        bne .feet
        jsr hat
        and #3
        cmp #2
        bcs .feet
        lda #<-1150
        sta ovf,x
        lda #>-1150
        sta ovl,x
        lda #0
        sta og,x
.feet   lda og,x
        beq .flies
        jsr ounder
        bne .meets
        sta og,x
        sta ovf,x
        sta ovl,x
.flies  jsr drop
        sta oldf
        lda ovl,x
        bmi .meets
        lda oy,x
        clc
        adc #21
        and #$f8
        cmp oldf
        bcc .meets
        sta oldf
        jsr ounder
        beq .meets
        sta og,x
        lda oldf
        sec
        sbc #21
        sta oy,x
        lda #0
        sta oyf,x
        sta ovf,x
        sta ovl,x
.meets  jsr ingas               ; dizzy in the cloud
        bcc +
        lda #180
        sta ot,x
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
        sec                     ; away from him
        lda ox,x
        sbc xl
        lda oxh,x
        sbc xh
        lda #0
        bcs +
        lda #2
+       sta od,x
.near   lda tmp
        cmp #17
        bcs .rr
        lda tmp2
        cmp #17
        bcs .rr
        lda ot,x
        bne killrat
        lda ground
        bne .bite
        lda oy,x                ; from above?
        sec
        sbc yl
        bcc .bite
        cmp #3
        bcc .bite
        ldy vyl                 ; on his way up over it: nothing happens
        bmi .rr
        jsr killrat
        lda #<-900
        sta vyf
        lda #>-900
        sta vyl
.rr     rts
.bite   lda tmp
        cmp #14
        bcs .rr
        lda tmp2
        cmp #11
        bcs .rr
        lda #1
        sta ouch
        rts
oldf    !byte 0

killrat lda #2
        sta os,x
        lda #<-700
        sta ovf,x
        lda #>-700
        sta ovl,x
        lda #4
        jsr startsfx
        lda #3
        ldy #3
        jsr score
        jmp found

; ---------------------------------------------------------------- on the moon: he weighs next to nothing. Eight times two bars of the waltz
RSEC    = 96
LIGHT   = 50                    ; so much of the gravity is not there
MJUMP   = -690
gomoon  lda #1
        sta used
        ldx #13
        lda #0
-       sta th,x
        dex
        bpl -
        sta nth
        sta gas
        sta vyf
        sta vyl
        sta xh
        sta ground
        ldy #P_MOON
        jsr room
        lda #24
        sta xl
        lda #110
        sta yl
        lda #1
        sta pgr
        sta safe
        lda #8
        sta csec
        lda #RSEC
        sta cfrm
        sei
        jsr waltz_init
        lda #1
        sta onmoon
        cli
        lda #7
        jsr startsfx
        jmp digit
inmoon  jsr things
        lda nth
        cmp th_n
        beq .home
        dec cfrm
        bne .float
        lda #RSEC
        sta cfrm
        dec csec
        beq .home
        jsr digit
.float  lda ground
        bne .stood
        lda pgr
        beq .light
        lda vyl                 ; he has just jumped
        bpl .light
        lda #<MJUMP
        sta vyf
        lda #>MJUMP
        sta vyl
        bne .stood
.light  sec
        lda vyf
        sbc #LIGHT
        sta vyf
        bcs +
        dec vyl
+       lda nogas               ; a fart is a rocket up here
        cmp #100
        bne .stood
        lda #<-560
        sta vyf
        lda #>-560
        sta vyl
.stood  lda ground
        sta pgr
        rts
.home   sei
        jsr pawson
        lda #0
        sta onmoon
        sta $d404
        sta $d40b
        cli
        sta th_n
        sta gas
        ldy #P_ROOM
        jsr room
        ldx nitems              ; what he had taken is still gone
        dex
-       lda taken,x
        beq +
        jsr erase
+       dex
        bpl -
        ldx #13
        lda #0
-       sta th,x
        dex
        bpl -
        sta vyf
        sta vyl
        sta ground
        sta xh
        sta tvc
        lda #1
        sta pgr
        lda #200
        sta tvt
        lda #250
        sta xl
        lda #96
        sta yl
        lda #90
        sta safe
        jsr fresh
        lda #7
        jmp startsfx

; ---------------------------------------------------------------- sprites, after draw
vdraw   lda lv_kind
        cmp #14
        bne .droom
        lda #%01101010          ; black does not show in space: dark grey and a glass helmet
        sta s7_mc
        lda #3
        sta s7_col
        lda #11
        sta $d027
        sec
        lda xl
        ldy dir
        beq +
        sbc #4
        sta px
        lda xh
        sbc #0
        jmp ++
+       clc
        adc #5
        sta px
        lda xh
        adc #0
++      sta pxh
        lda yl
        clc
        adc #50-4
        sta py
        lda #F_HELM
        ldx #7
        jmp spr
.droom  lda #0
        sta $d027
        sta $d029
        sta $d02b
        lda #9
        sta $d02a
        sta $d02c
        lda #8
        sta s7_col
        lda #%11101010
        sta s7_mc
        ldx #1
.dr     lda os,x
        beq .dn
        jsr place
        lda #F_RAT+8            ; on its back
        sta tmp
        lda os,x
        cmp #2
        beq ++
        lda #F_RAT
        ldy ot,x
        beq +
        sty tmp
        lsr tmp                 ; dizzy: shakes
        lsr tmp
        bcc +
        inc px
        bne +
        inc pxh
+       sta tmp
        lda ot,x
        bne ++
        lda og,x
        beq ++
        lda ox,x
        and #8
        beq ++
        lda #F_RAT+4
        sta tmp
++      lda tmp
        clc
        adc od,x
        pha
        txa
        tay
        asl
        clc
        adc #2
        tax
        pla
        jsr spr
        clc
        adc #0
        inx
        lda s_ptr-1,x
        clc
        adc #1
        jsr spr
        tya
        tax
.dn     dex
        bpl .dr
        lda os+2
        beq .rd
        ldx #2
        jsr place
        lda clock
        lsr
        lsr
        lsr
        lda #F_EMBER
        adc #0
        ldx #7
        jmp spr
.rd     rts

        !zone z_ylib {
        !source "src/ylib.asm"
        }
        !zone z_waltz {
        !source "src/waltz.asm"
        }
        !source "build/liv_tiles.inc"
        !if * > $c000 { !error "too long: the living room" }
!warn "living room ends at ", *
