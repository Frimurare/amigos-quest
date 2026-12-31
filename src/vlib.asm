; ---------------------------------------------------------------- what the last levels share (src/server.asm and the ones after it), on top of src/ylib.asm
; the level gives P_SPR, NOBJ and the tables of tools/newlev.py
GR      = 56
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
; all of the variables to nothing, the two mice out of it. a = things more than the bones
vclear  clc
        adc nitems
        sta left
        lda #1
        sta door                ; a lost life unpacks the picture again
        sta mgone
        sta mgone+1
        ldx #v_end-v_vars
        lda #0
-       sta v_vars-1,x
        dex
        bne -
        rts
hat     lda rnd                 ; a number out of the hat
        asl
        bcc +
        eor #$1d
+       eor clock
        adc #7
        sta rnd
        rts
; frame is over: was he hurt?
vhurt   lda ground
        sta pgr
        lda won
        bne .r
        lda ouch
        beq .r
        lda safe
        bne .r
        jmp hurt2               ; may start the level again: nothing after this
.r      rts

; object x falls. a = the line of its feet before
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
; falls and lands on what is there: carry set = it stands now
falls   jsr drop
        sta oldf
        lda ovl,x
        bmi .no
        lda oy,x
        clc
        adc #21
        and #$f8
        cmp oldf
        bcc .no
        sta oldf
        jsr ounder
        beq .no
        lda oldf
        sec
        sbc #21
        sta oy,x
        lda #0
        sta oyf,x
        sta ovf,x
        sta ovl,x
        sec
        rts
.no     clc
        rts
oldf    !byte 0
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
; the middle of Amigo in half pixels, how far from tmp2. carry set = he is to the right
half    lda xh
        lsr
        lda xl
        ror
        clc
        adc #6
        sec
        sbc tmp2
        bcs +
        eor #$ff
        adc #1
        clc
+       rts
; object x away from him (or, eor #2, towards him)
fromhim sec
        lda ox,x
        sbc xl
        lda oxh,x
        sbc xh
        lda #0
        bcs +
        lda #2
+       sta od,x
        rts
; object x and Amigo: a = 0 nothing, 1 he comes down on it (and bounces), 2 it bites, 3 a bark, 4 the cloud
meets   jsr ingas
        lda #4
        bcs .m
        jsr dist
        lda bark
        cmp #17
        bne .near
        lda tmp
        cmp #64
        bcs .near
        lda tmp2
        cmp #24
        lda #3
        bcc .m
.near   lda tmp
        cmp #16
        bcs .far
        lda tmp2
        cmp #18
        bcs .far
        lda ground
        bne .bite
        lda oy,x                ; from above?
        sec
        sbc yl
        bcc .bite
        cmp #3
        bcc .bite
        ldy vyl
        bmi .far
        lda #<-900
        sta vyf
        lda #>-900
        sta vyl
        lda #1
.m      rts
.bite   lda tmp
        cmp #13
        bcs .far
        lda tmp2
        cmp #10
        bcs .far
        lda #2
        rts
.far    lda #0
        rts

; a block of cells: a = its number, column x, row y. Keeps x
block   stx blx
        sty bly
        sta bln
        txa
        pha
        ldx bln
        lda tb_cl,x
        sta .bc+1
        lda tb_ch,x
        sta .bc+2
        lda tb_kl,x
        sta .bk+1
        lda tb_kh,x
        sta .bk+2
        lda tb_w,x
        sta blw
        lda tb_h,x
        sta blh
        ldx #0
.brow   ldy bly
        lda rowlo,y
        clc
        adc blx
        sta .bs+1
        sta .bq+1
        lda rowhi,y
        adc #>(SCREEN-ATTR)
        sta .bs+2
        adc #$d8->SCREEN
        sta .bq+2
        ldy #0
.bc     lda $ffff,x
.bs     sta $ffff,y
.bk     lda $ffff,x
.bq     sta $ffff,y
        inx
        iny
        cpy blw
        bne .bc
        inc bly
        dec blh
        bne .brow
        pla
        tax
        rts
blx     !byte 0
bly     !byte 0
bln     !byte 0
blw     !byte 0
blh     !byte 0

; sprite x (8-11 = 2-5 below the line): picture a at px, py. Keeps x
vspr    sta s_ptr,x
        lda pxh
        cmp #$ff
        bne +
        lda px
        cmp #<-24
        bcc .hide
        lda pxh
+       lda px
        clc
        adc #24
        sta s_x,x
        lda pxh
        adc #0
        tay
        lda py
        sta s_y,x
        cpx #8
        bcs .low
        lda s_on
        ora bits,x
        sta s_on
        tya
        beq .hide
        lda s_msb
        ora bits,x
        sta s_msb
.hide   rts
.low    lda l_on
        ora bits-6,x
        sta l_on
        tya
        beq .hide
        lda l_msb
        ora bits-6,x
        sta l_msb
        rts
; object x in two layers: black picture a in sprite y, the coloured one after it in the next. Keeps x
two     pha
        stx twox
        sty twoy
        jsr place
        ldx twoy
        pla
        pha
        jsr vspr
        inx
        pla
        clc
        adc #1
        jsr vspr
        ldx twox
        rts
twox    !byte 0
twoy    !byte 0
vblack  lda #0
        sta $d027
        sta $d029
        sta $d02b
        rts
; a things done: points a hundred, the sound of it
gets    ldy #3
        jsr score
        lda #3
        jmp startsfx

        !ifdef ROOMS {
; another picture in the middle of a level: y = its place in the list. The music goes on
room    lda #$0b
        sta $d011
        lda #0
        sta s_on
        sta l_on
        sta $d015
        ldx #27
-       lda SCREEN,x  
        sta hudy,x
        dex
        bpl -
        lda #>LV
        jsr blob
        ldx #27
-       lda hudy,x
        sta SCREEN,x  
        dex
        bpl -
        jsr colours
        lda #$1b
        sta $d011
        rts
hudy    !fill 28,0             ; the whole line, also COWARD
        }

        !ifdef FLUNG {
; thrown up (thr, thrf = his speed): main.asm brakes everybody who does not hold up, so the rest of the way is added here
flung   lda thr
        beq .fr2
        lda ground
        bne .fend
        clc
        lda thrf
        adc #GR
        sta thrf
        bcc +
        inc thr
+       lda thrf
        sta vyf
        lda thr
        sta vyl
        cmp #$fe
        bcs .fend
        lda #0
        sta vyf
        lda #$fe
        sta vyl
        lda thr
        clc
        adc #2
        adc yl
        cmp #18
        bcs +
        lda #18
+       sta yl
        rts
.fend   lda #0
        sta thr
.fr2    rts
        }
