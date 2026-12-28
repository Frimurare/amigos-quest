; ---------------------------------------------------------------- the giant birch, group 13. Assembled by itself for OVL ($b000).
; lv_kind 21: he climbs the trunk, seen from behind. The trunk rolls down in its own characters. Twigs fall (they shake first), magpies come from the sides (bark!),
; hanging twigs swing (he slips), stubs are in the way, the wind pushes. At the top another picture: the branches and the nest. Picture tools/birch.py, sprites
; tools/birspr.py, music tools/tracks.py (Grieg)
        !to "build/birch.bin", plain
        !source "build/birchmain.inc"
        !source "build/birch_frames.inc"
NOTHINGS = 1
ROOMS   = 1
NOBJ    = 5
TOP     = 200                   ; how high, in cells
HALF    = 100
XMIN    = 92
XMAX    = 204
CYTOP   = 112                   ; he never gets further up on the screen
        * = OVL
        jmp vload
        jmp vleave
        jmp vinit
        jmp vframe
        jmp vdraw
        jmp tr_init
        jmp tr_play
P_TOP   = 2                     ; places in the list at PACKED
P_SPR   = 6
t_tempo !byte 7
attop   !byte 0                 ; he has been up there: a lost life begins there
halfway !byte 0                 ; or in the middle

vinit   lda #90
        jsr vclear
        lda #240
        sta wt
        lda #150
        sta lazy
        lda attop
        beq +
        jmp totop
+       lda #163
        sta cy
        lda halfway
        beq ++
        lda #0
-       clc                     ; no grass there
        adc #1
        sta hs
        jsr lawn
        lda hs
        cmp #4
        bne -
        lda #HALF
        sta hs
        ldy #0
-       lda sc_h,y
        iny
        cmp #HALF
        bcc -
        dey
        sty sp_
++      jmp meter

v_vars
ouch    !byte 0
ox      !fill NOBJ,0
oxh     !fill NOBJ,0
oy      !fill NOBJ,0
oyf     !fill NOBJ,0
ovf     !fill NOBJ,0
ovl     !fill NOBJ,0
od      !fill NOBJ,0            ; 0 right, 2 left
os      !fill NOBJ,0            ; what it is, O_...
ot      !fill NOBJ,0
ob      !fill NOBJ,0            ; the middle of the swing
hl      !byte 0                 ; pixels 0-7
hs      !byte 0                 ; cells
sp_     !byte 0                 ; where in the script
cy      !byte 0
moved   !byte 0
slip    !byte 0
wt      !byte 0                 ; wind: frames / 2 until the next gust
gust    !byte 0                 ; frames left of this one
wd      !byte 0
lazy    !byte 0
pgr     !byte 0
rnd     !byte 0
v_end
O_WAIT  = 1                     ; a twig that shakes at the top
O_TWIG  = 2
O_MAG   = 3
O_SWING = 4
O_STUB  = 5
O_BONE  = 6
O_LEAF  = 7
O_DEAD  = 8

vframe  lda #0
        sta ouch
        sta moved
        lda attop
        beq +
        jmp upthere
+       jsr climb
        jsr wind
        ldx #NOBJ-1
-       lda os,x
        beq +
        jsr object
+       dex
        bpl -
        lda hs
        cmp #TOP
        bcc +
        lda #1
        sta attop
        lda #1
        ldy #2
        jsr score
        lda #3
        jsr startsfx
        jmp totop
+       jmp vhurt

; ---------------------------------------------------------------- up the trunk
climb   lda #0                  ; he hangs on: nothing of what amigo has done up and down
        sta vyf
        sta vyl
        sta yf
        sta ground
        lda slip
        beq .free
        dec slip
        lda cy
        clc
        adc #2
        cmp #163
        bcc +
        lda #163
+       sta cy
        bne .place
.free   lda joy
        lsr
        bcc .noup
        jsr blocked
        bcs .place
        lda #150
        sta lazy
        lda cy
        cmp #CYTOP+1
        bcc .roll
        dec cy
        bne .place
.roll   jsr scroll
        jmp .place
.noup   lsr
        bcc .place
        lda cy
        cmp #163
        bcs .place
        inc cy
.place  lda cy
        sta yl
        lda xh                  ; stays on the trunk
        bne .right
        lda xl
        cmp #XMIN
        bcs +
        lda #XMIN
        sta xl
+       cmp #XMAX
        bcc .lz
.right  lda #XMAX
        sta xl
        lda #0
        sta xh
.lz     lda clock               ; he who waits too long gets a twig on his head
        and #1
        beq .rc
        dec lazy
        bne .rc
        lda #110
        sta lazy
        jsr slot
        bmi .rc
        lda xl
        jmp newtwig
.rc     rts

; a stub just above him? carry set = he cannot go on
blocked ldx #NOBJ-1
.b      lda os,x
        cmp #O_STUB
        bne .nb
        jsr dist
        lda tmp
        cmp #17
        bcs .nb
        lda yl
        sec
        sbc oy,x
        cmp #20
        bcs .nb
        cmp #4
        bcc .nb
        sec
        rts
.nb     dex
        bpl .b
        clc
        rts

; the trunk one pixel down
ROLL    = CHARS+TRUNK*8
NC      = 20                    ; TRW + 4
scroll  inc moved
        !for i,0,NC-1 {
        lda ROLL+i*32+31
        sta .sv+i
        }
        ldx #30
.rl     !for i,0,NC-1 {
        lda ROLL+i*32,x
        sta ROLL+i*32+1,x
        }
        dex
        bmi +
        jmp .rl
+       !for i,0,NC-1 {
        lda .sv+i
        sta ROLL+i*32
        }
        inc hl
        lda hl
        and #7
        bne .rs
        inc hs
        jsr meter
        lda hs
        cmp #HALF
        bne +
        sta halfway
+       cmp #5
        bcs .script
        jsr lawn
.script ldy sp_                 ; what comes now?
        lda sc_h,y
        cmp hs
        bne .rs
        inc sp_
        lda sc_x,y
        sta tmp
        lda sc_t,y
        sta tmp2
        jsr slot
        bmi .script
        jsr newobj
        jmp .script
.rs     rts
.sv     !fill NC,0

; a free place: x, minus = none
slot    ldx #NOBJ-1
-       lda os,x
        beq +
        dex
        bpl -
+       txa
        rts
; the grass is left behind: row 20 + hs shows the tree again, the edge one row further down
lawn    lda hs
        clc
        adc #20
        sta tmp2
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
        tya
        and #3
        sta tmp
        ldy #39
.lc     tya
        sec
        sbc #TRC
        ldx #8+1
        cmp #TRW
        bcc +
        tya
        and #3
        clc
        adc #TRW
        ldx #8+5
+       asl
        asl
        adc tmp
        adc #TRUNK
        sta (ptr),y
        txa
        sta (ptr3),y
        dey
        bpl .lc
        lda #T_gr0
        jsr .grow
        lda #T_gr1
.grow   inc tmp2
        ldy tmp2
        cpy #25
        bcs .rs2
        ldx #36
        sta tmp
-       ldy tmp2
        lda tmp
        jsr block
        dex
        dex
        dex
        dex
        bpl -
.rs2    rts

; how high he is, in metres, in the score line
meter   lda hs
        lsr
        lsr
        lsr
        ldx #DIGIT0
-       cmp #10
        bcc +
        sbc #10
        inx
        bne -
+       clc
        adc #DIGIT0
        sta SCREEN+30
        stx SCREEN+29
        lda #13                 ; M
        sta SCREEN+31
        lda #7
        sta $d800+29
        sta $d800+30
        sta $d800+31
        rts

; ---------------------------------------------------------------- the wind
wind    lda gust
        bne .blows
        lda hs
        cmp #60
        bcc .rw
        lda clock
        and #1
        bne .rw
        dec wt
        bne .rw
        jsr hat
        and #2
        sta wd
        jsr hat
        and #63
        adc #130
        sta wt
        lda #150
        sta gust
        lda #7
        jmp startsfx
.blows  dec gust
        lda gust
        and #31                 ; yellow leaves
        bne +
        jsr slot
        bmi +
        lda #O_LEAF
        sta tmp2
        jsr hat
        and #127
        adc #30
        sta oy,x
        jsr newside
+       lda gust                ; the leaves come first
        cmp #110
        bcs .rw
        and #3
        beq .rw
        lda wd
        bne .wl
        inc xl
        bne .rw
        inc xh
.rw     rts
.wl     lda xl
        bne +
        dec xh
+       dec xl
        rts
; from the side the wind comes from: kind tmp2 in place x
newside lda tmp2
        sta os,x
        lda wd
        sta od,x
        jmp edgex

; ---------------------------------------------------------------- something new: kind tmp2, x tmp
newobj  lda tmp2
        cmp #O_MAG
        beq .mag
        cmp #O_WAIT
        beq .twig
        sta os,x
        lda tmp
        sta ox,x
        sta ob,x
        lda #0
        sta oxh,x
        sta ot,x
        lda #6
        sta oy,x
        rts
.twig   lda tmp
newtwig sta ox,x
        lda #0
        sta oxh,x
        sta ovf,x
        lda #1
        sta ovl,x
        lda #O_WAIT
        sta os,x
        lda #22
        sta oy,x
        lda #45
        sta ot,x
        rts
.mag    sta os,x
        lda tmp                 ; 0 from the left, 2 from the right
        sta od,x
        lda cy
        sta oy,x
        jsr edgex
        lda #12
        jmp startsfx

object  tay
        lda o_l-1,y
        sta .oj+1
        lda o_h-1,y
        sta .oj+2
.oj     jmp $ffff
o_l     !byte <owait,<otwig,<omag,<oswing,<ostub,<obone,<oleaf,<odead
o_h     !byte >owait,>otwig,>omag,>oswing,>ostub,>obone,>oleaf,>odead

owait   dec ot,x
        bne .ro
        lda #O_TWIG
        sta os,x
.ro     rts
otwig   jsr drop
        lda ovl,x               ; not too fast
        cmp #3
        bcc +
        lda #0
        sta ovf,x
        lda #3
        sta ovl,x
+       lda oy,x
        cmp #196
        bcs .gone
        jsr near
        bcs .ro
        lda #1
        sta ouch
.gone   lda #0
        sta os,x
        rts
; close enough to hurt? carry clear = yes
near    jsr dist
        lda tmp
        cmp #14
        bcs +
        lda tmp2
        cmp #13
+       rts

omag    lda #2
        jsr movex
        bcs .gone
        lda clock               ; comes to his height
        and #3
        bne +
        lda oy,x
        cmp cy
        beq +
        bcc .lower
        dec oy,x
        bne +
.lower  inc oy,x
+       lda ot,x                ; scared already
        bne .ro
        jsr ingas
        bcs .scare
        jsr dist
        lda bark
        cmp #14                 ; a few frames are enough here
        bcc +
        lda tmp
        cmp #90
        bcs +
.scare  lda #1
        sta ot,x
        lda od,x
        eor #2
        sta od,x
        lda #12
        jsr startsfx
        lda #1
        ldy #3
        jmp score
+       lda tmp
        cmp #15
        bcc *+5
        jmp .ro
        lda tmp2
        cmp #12
        bcc *+5
        jmp .ro
        lda #1
        sta ouch
        rts

rolls   lda oy,x                ; goes down with the trunk. carry set = gone
        clc
        adc moved
        sta oy,x
        cmp #196
        bcc +
        lda #0
        sta os,x
+       rts
oswing  jsr rolls
        bcc *+5
        jmp .ro
        lda ot,x                ; to and fro
        clc
        adc #1
        sta ot,x
        lsr
        lsr
        and #31
        tay
        lda ob,x
        clc
        adc sine,y
        sta ox,x
        lda slip
        bne .rs3
        jsr near
        bcs .rs3
        lda #20                 ; he slips
        sta slip
        lda #15
        jmp startsfx
.rs3    rts
sine    !byte 0,7,14,20,26,30,33,35,36,35,33,30,26,20,14,7,0,-7,-14,-20,-26,-30,-33,-35,-36,-35,-33,-30,-26,-20,-14,-7
ostub   jmp rolls
obone   jsr rolls
        bcs .rs3
        jsr near
        bcs .rs3
        lda #0
        sta os,x
        inc SCREEN+27           ; two digits
        lda SCREEN+27
        cmp #DIGIT0+10
        bcc +
        lda #DIGIT0
        sta SCREEN+27
        inc SCREEN+26
+       lda #1
        jmp gets
oleaf   lda #4
        jsr movex
        bcc +
        lda #0
        sta os,x
+       lda clock
        lsr
        bcc .rs3
        inc oy,x
        rts
odead   jsr drop
        lda oy,x
        cmp #190
        bcc .rs3
        lda #0
        sta os,x
        lda #200
        sta ot,x
        rts

; what comes, by the height in cells
sc_h    !byte 6,12,18,26,30,37,43,49,55,60,66,71,77,83,88,94,99,104,109,114,119,125,130,135,140,144,149,154,158,163,168,172,176,181,186,255
sc_t    !byte O_BONE,O_WAIT,O_STUB,O_WAIT,O_MAG,O_STUB,O_SWING,O_BONE,O_WAIT,O_WAIT,O_MAG,O_STUB,O_BONE,O_SWING,O_WAIT,O_STUB,O_MAG,O_WAIT,O_STUB,O_BONE,O_SWING,O_WAIT,O_MAG,O_STUB,O_STUB,O_WAIT,O_BONE,O_SWING,O_MAG,O_WAIT,O_STUB,O_WAIT,O_MAG,O_SWING,O_BONE,0
sc_x    !byte 130,150,150,110,0,120,148,190,130,170,2,170,104,140,180,140,0,120,180,150,156,110,2,110,150,190,120,148,0,150,130,180,2,148,148,0

; ---------------------------------------------------------------- the top: another picture, he walks on the branches
totop   ldy #P_TOP
        jsr room
        ldx #5
        lda #0
-       sta taken,x
        dex
        bpl -
        ldx #NOBJ-1
-       sta os,x
        dex
        bpl -
        sta gas
        sta gust
        sta yf
        sta vyf
        sta vyl
        sta xh
        lda nitems
        sta left
        lda lv_sx
        sta xl
        lda lv_sy
        sta yl
        lda #2
        sta ground
        lda #60
        sta ot
        lda #180
        sta ot+1
        lda #100
        sta safe
        rts

upthere jsr wind
        ldx #1
.m      lda os,x
        beq .none
        cmp #O_DEAD
        bne +
        jsr odead
        jmp .nm
+       jsr flies
.nm     dex
        bpl .m
        ldx #NOBJ-1             ; the leaves
-       lda os,x
        cmp #O_LEAF
        bne +
        jsr oleaf
+       dex
        cpx #2
        bcs -
        jmp vhurt
.none   lda clock
        and #1
        bne .nm
        dec ot,x
        bne .nm
        lda #O_MAG
        sta os,x
        jsr hat
        and #2
        sta od,x
        jsr aims
        jsr edgex
        lda #12
        jsr startsfx
        jmp .nm
; the next time it flies where he is now
aims    lda yl
        cmp #150
        bcc +
        lda #150
+       sta ob,x
        sta oy,x
        rts
flies   lda clock               ; three pixels in two frames
        and #1
        clc
        adc #1
        jsr movex
        bcc +
        lda od,x
        eor #2
        sta od,x
        jsr aims
        jsr edgex
+       lda ot,x
        clc
        adc #1
        sta ot,x
        lsr
        lsr
        and #31
        tay
        lda sine,y
        cmp #$80                ; a quarter of that, up and down
        ror
        cmp #$80
        ror
        clc
        adc ob,x
        sta oy,x
        jsr meets
        tay
        beq .rf
        cpy #2
        beq .bites
        cpy #3
        beq .away
        lda #O_DEAD
        sta os,x
        lda #0
        sta ovf,x
        sta oyf,x
        lda #$fe
        sta ovl,x
        lda #4
        jsr startsfx
        lda #3
        ldy #3
        jmp score
.bites  lda #1
        sta ouch
.rf     rts
.away   jsr fromhim
        lda #12
        jmp startsfx

; ---------------------------------------------------------------- sprites, after draw
vdraw   lda attop
        bne .objs
        lda hl                  ; from behind, hand over hand
        and #15
        cmp #8
        lda cy
        cmp #CYTOP+1
        bcc +
        and #8                  ; before the trunk begins to roll
        cmp #8
        bcs .two
        bcc .one
+       lda hl
        and #8
        beq .one
.two    lda #2
        bne .setc
.one    lda #0
.setc   clc
        adc #F_CLIMB
        sta s_ptr
        adc #1
        sta s_ptr+1
.objs   lda #%11111110
        sta s7_mc
        ldx #NOBJ-1
.d      ldy os,x
        beq .nd
        jsr place
        lda o_col-1,y
        pha
        lda o_frm-1,y
        cpy #O_WAIT
        bne +
        pha
        lda clock
        and #2
        clc
        adc px
        sta px
        pla
+       cpy #O_MAG
        beq .wings
        cpy #O_DEAD
        beq .wings
        cpy #O_LEAF
        beq .turns
        cpy #O_SWING
        bne .f
        lda ot,x                ; leans the way it goes
        lsr
        lsr
        and #31
        tay
        lda lean,y
        clc
        adc #F_SWING
        bne .f
.wings  clc
        adc od,x
.turns  sta tmp
        lda clock
        lsr
        lsr
        lsr
        and #1
        clc
        adc tmp
.f      sta tmp
        pla
        cpx #4
        bne +
        sta s7_col
        beq .put
        bne .put
+       sta $d029,x
.put    txa
        pha
        lda spro,x
        tax
        lda tmp
        jsr spr
        pla
        tax
.nd     dex
        bpl .d
        rts
spro    !byte 2,3,4,5,7
o_col   !byte 9,9,0,5,9,7,7,0
o_frm   !byte F_TWIG,F_TWIG,F_MAG,F_SWING,F_STUB,F_BONE,F_LEAF,F_MAG
lean    !byte 1,1,2,2,2,2,1,1,1,1,0,0,0,0,1,1,1,1,0,0,0,0,1,1,1,1,2,2,2,2,1,1

        !zone z_ylib {
        !source "src/ylib.asm"
        }
        !zone z_vlib {
        !source "src/vlib.asm"
        }
        !zone z_tracks {
        !source "src/tracks.asm"
        }
        !source "build/tune_dawn.inc"
        !source "build/birch_tiles.inc"
        !if NC != TRW+4 { !error "columns" }
        !if * > $c000 { !error "too long: the birch" }
!warn "birch ends at ", *
