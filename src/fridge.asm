; ---------------------------------------------------------------- the refrigerator, group 14. Assembled by itself for OVL ($b000).
; lv_kind 22: everything is icy, he slides. Eggs roll down from shelf to shelf. Now and then the door shuts: dark, and the mould wakes up. In the light it sleeps and
; he can jump on it. Bump into the lamp and it is lit again. The tin of herring swells until it bursts: whoever stands on it flies up. Picture tools/fridge.py,
; sprites tools/frispr.py
        !to "build/frid.bin", plain
        !source "build/fridmain.inc"
        !source "build/frid_frames.inc"
NOTHINGS = 1
FLUNG   = 1
NMOULD  = 3
EGG     = 3
SPLAT   = 4
        * = OVL
        jmp vload
        jmp vleave
        jmp vinit
        jmp vframe
        jmp vdraw
        jmp minit2
        jmp music2
P_SPR   = 4                     ; place in the list at PACKED

vinit   lda #NMOULD
        jsr vclear
        ldx #NMOULD-1
-       lda m_y0,x
        sta oy,x
        lda m_x0,x
        asl
        sta ox,x
        lda #0
        rol
        sta oxh,x
        lda #1
        sta os,x
        dex
        bpl -
        lda #255
        sta lamp
        sta tinf
        lda #250
        sta lt
        lda #100
        sta ot+EGG
        lda xl
        sta sxl
        rts
;             mould: line, where it lies, how far it goes, in half pixels
m_y0    !byte 43,83,123
m_x0    !byte 60,130,90
m_min   !byte 34,38,10
m_max   !byte 102,138,98

v_vars
ouch    !byte 0
ox      !fill 5,0
oxh     !fill 5,0
oy      !fill 5,0
oyf     !fill 5,0
ovf     !fill 5,0
ovl     !fill 5,0
od      !fill 5,0               ; 0 right, 2 left
os      !fill 5,0               ; mould: 0 gone, 1 here, 3 squashed. The egg: 1 rolls, 2 falls
ot      !fill 5,0
dark    !byte 0
lamp    !byte 0                 ; what is shown
lt      !byte 0                 ; frames / 2 until it changes
tn      !byte 0                 ; the tin: frames / 4; from TINJET it squirts
tinf    !byte 0
sxf     !byte 0                 ; where he was, and how fast he slides
sxl     !byte 0
sxh     !byte 0
svf     !byte 0
svl     !byte 0
thr     !byte 0
thrf    !byte 0
pgr     !byte 0
rnd     !byte 0
v_end
TINJET  = 90

vframe  lda #0
        sta ouch
        jsr slide
        jsr flung
        jsr light
        jsr tin
        jsr moulds
        jsr eggs
        jmp vhurt

; ---------------------------------------------------------------- ice: what amigo did with x is done again, slowly
ACC     = 15
TOPV    = 440
slide   lda xl                  ; somewhere else altogether: fine
        sec
        sbc sxl
        clc
        adc #4
        cmp #9
        bcc +
        lda #0
        sta svf
        sta svl
        jmp .keep
+       lda joy
        and #8
        beq .nor
        ldy #ACC
        lda svl
        bpl +
        ldy #ACC+12             ; turns round
+       tya
        clc
        adc svf
        sta svf
        bcc +
        inc svl
+       lda svl
        bpl *+5
        jmp .go
        cmp #>TOPV
        bcs *+5
        jmp .go
        bne .maxr
        lda svf
        cmp #<TOPV
        bcc .go
.maxr   lda #<TOPV
        sta svf
        lda #>TOPV
        sta svl
        bne .go
.nor    lda joy
        and #4
        beq .none
        ldy #ACC
        lda svl
        bmi +
        ldy #ACC+12
+       sty tmp
        lda svf
        sec
        sbc tmp
        sta svf
        bcs +
        dec svl
+       lda svl
        bpl .go
        cmp #>-TOPV
        bcc .maxl
        bne .go
        lda svf
        cmp #<-TOPV
        bcs .go
.maxl   lda #<-TOPV
        sta svf
        lda #>-TOPV
        sta svl
        bne .go
.none   lda svl                 ; lets go: on he slides
        bmi .up_
        ora svf
        beq .go
        lda svf
        sec
        sbc #9
        sta svf
        bcs .go
        dec svl
        bpl .go
        bmi .halt
.up_    lda svf
        clc
        adc #9
        sta svf
        bcc .go
        inc svl
        bne .go
.halt   lda #0
        sta svf
        sta svl
.go     clc
        lda sxf
        adc svf
        sta xf
        lda sxl
        adc svl
        sta xl
        lda svl
        and #$80
        beq +
        lda #$ff
+       adc sxh
        sta xh
        bmi .left_
        beq .low
        lda xl
        cmp #<280
        bcc .keep
        lda #<280
        ldy #>280
        bne .wall
.low    lda xl
        cmp #16
        bcs .keep
.left_  lda #16
        ldy #0
.wall   sta xl
        sty xh
        lda svl                 ; bounces off the wall, half as fast
        pha
        lda #0
        sec
        sbc svf
        sta svf
        lda #0
        sbc svl
        cmp #$80
        ror
        sta svl
        ror svf
        pla
.keep   lda xf
        sta sxf
        lda xl
        sta sxl
        lda xh
        sta sxh
        rts

; ---------------------------------------------------------------- the lamp goes out when somebody shuts the door
light   lda clock
        and #1
        bne .hit
        dec lt
        bne .hit
        lda dark
        bne .on
        lda #1                  ; dark for eleven seconds, if he does nothing about it
        sta dark
        lda #10
        jsr startsfx
        lda #250
        bne .set
.hit    lda dark                ; his head against the lamp
        beq .shown
        lda yl
        cmp #32
        bcs .shown
        lda xh
        bne .shown
        lda xl
        cmp #96
        bcc .shown
        cmp #150
        bcs .shown
        lda #1
        ldy #3
        jsr score
.on     lda #0
        sta dark
        lda #8
        jsr startsfx
        lda #240
.set    sta lt
.shown  ldy #1                  ; it flickers before it goes out
        lda dark
        bne .off
        lda lt
        cmp #35
        bcs .is
        and #4
        beq .is
.off    dey
.is     cpy lamp
        beq .rl
        sty lamp
        tya
        beq +
        lda #3                  ; cyan, or blue
        ldx #14
        bne ++
+       lda #6
        ldx #11
++      sta lv_bg
        stx lv_bg+2
        tya
        clc
        adc #T_lamp0
        ldx #14
        ldy #2
        jmp block
.rl     rts

; ---------------------------------------------------------------- the tin of herring
tin     lda clock
        and #3
        bne .pic
        inc tn
        lda tn
        cmp #TINJET
        bne +
        lda #7
        jsr startsfx
        lda #14
        jsr startsfx
        jmp .pic
+       cmp #TINJET+16
        bcc .pic
        lda #0
        sta tn
        ldx #TINC+1
        ldy #TINR-1
-       lda #T_nojet
        jsr block
        lda bly                 ; block has gone one row down
        sec
        sbc #2
        tay
        cpy #14
        bcs -
.pic    ldy #3
        lda tn
        cmp #TINJET
        bcs .open
        dey
        cmp #TINJET-20
        bcs .shake
        dey
        cmp #TINJET-50
        bcs .t
        dey
        bpl .t
.shake  lda clock               ; about to burst
        and #4
        bne .t
        dey
        bpl .t
.open   jsr jet
        ldy #3
.t      cpy tinf
        beq .rt
        sty tinf
        tya
        clc
        adc #T_tin0
        ldx #TINC
        ldy #TINR
        jmp block
.rt     rts
jet     lda clock
        and #3
        bne .lift
        lda clock
        lsr
        lsr
        and #1
        clc
        adc #T_jet0
        sta jf
        ldx #TINC+1
        ldy #TINR-1
-       lda jf
        jsr block
        lda bly
        sec
        sbc #2
        tay
        cpy #14
        bcs -
.lift   lda thr                 ; him, too
        bne .rt
        lda #(TINC+2)*4
        sta tmp2
        jsr half
        cmp #14
        bcs .rt
        lda yl
        cmp #90
        bcc .rt
        lda #<-1800
        sta thrf
        lda #>-1800
        sta thr
        lda #$fe
        sta vyl
        lda #0
        sta vyf
        sta ground
        lda #13
        jmp startsfx
jf      !byte 0

; ---------------------------------------------------------------- mould
moulds  ldx #NMOULD-1
.m      lda os,x
        beq .nm
        jsr mould
.nm     dex
        bpl .m
        rts
mould   cmp #3
        bne +
        dec ot,x                ; flat, for a moment
        bne .rm
        lda #0
        sta os,x
.rm     rts
+       lda dark
        beq .meet
        lda clock               ; awake: after him, if he is on its shelf
        and #1
        beq .meet
        jsr dist
        lda tmp2
        cmp #20
        bcs .pace
        jsr fromhim
        lda od,x
        eor #2
        sta od,x
.pace   lda #1
        jsr movex
        lda oxh,x
        lsr
        lda ox,x
        ror
        ldy od,x
        bne .l
        cmp m_max,x
        bcc .meet
        lda m_max,x
        bcs .turn
.l      cmp m_min,x
        bcs .meet
        lda m_min,x
.turn   asl
        sta ox,x
        lda #0
        rol
        sta oxh,x
        lda od,x
        eor #2
        sta od,x
.meet   jsr meets
        tay
        beq .rm
        cpy #4
        beq .dies
        cpy #3
        beq .rm
        lda dark                ; in the light it is harmless, and soft
        bne .awake
        cpy #1
        bne .rm
.dies   lda #3
        sta os,x
        lda #40
        sta ot,x
        lda #4
        jsr startsfx
        lda #3
        ldy #3
        jsr score
        txa
        pha
        jsr found
        pla
        tax
        rts
.awake  cpy #2
        beq *+5
        jmp .rm
        lda #1
        sta ouch
        rts

; ---------------------------------------------------------------- the eggs
eggs    ldx #SPLAT
        lda os,x
        beq +
        dec ot,x
        bne +
        lda #0
        sta os,x
+       ldx #EGG
        lda os,x
        bne .rolls
        lda clock
        and #1
        bne .re
        dec ot,x
        bne .re
        lda #56                 ; the next one falls out of the tray
        sta ox,x
        lda #0
        sta oxh,x
        sta od,x
        sta oyf,x
        sta ovf,x
        sta ovl,x
        lda #43
        sta oy,x
        lda #1
        sta os,x
        lda #15
        jmp startsfx
.re     rts
.rolls  cmp #2
        beq .falls
        lda clock
        and #3
        cmp #1
        lda #1
        adc #0                  ; seven pixels in four frames
        jsr movex
        lda oxh,x
        beq +
        lda ox,x
        cmp #<284
        bcs .crash
+       lda ox,x
        ora oxh,x
        cmp #14
        bcs +
        lda oxh,x
        beq .crash
+       jsr ounder
        bne .touch
        lda #2
        sta os,x
        bne .touch
.falls  jsr falls
        bcc .touch
        lda #1
        sta os,x
        lda od,x
        eor #2
        sta od,x
        lda #15
        jsr startsfx
.touch  jsr ingas
        bcs .crack
        jsr dist
        lda tmp
        cmp #14
        bcs .re
        lda tmp2
        cmp #13
        bcs .re
        lda ground
        bne .hits
        ldy vyl
        bmi .hits
        lda oy,x
        sec
        sbc yl
        bcc .hits
        cmp #4
        bcc .hits
        lda #<-900              ; on top of it
        sta vyf
        lda #>-900
        sta vyl
.crack  lda #1
        ldy #3
        jsr score
        jmp .crash
.hits   lda #1
        sta ouch
.crash  ldy ox,x                ; an omelette
        lda oxh,x
        ldx #SPLAT
        sta oxh,x
        tya
        sta ox,x
        lda oy+EGG
        sta oy,x
        lda #40
        sta ot,x
        sta os,x
        ldx #EGG
        lda #0
        sta os,x
        jsr hat
        and #31
        adc #60
        sta ot,x
        lda #4
        jmp startsfx

; ---------------------------------------------------------------- sprites, after draw
vdraw   jsr vblack
        ldy #5
        lda dark
        beq +
        ldy #6                  ; only the eyes
+       sty scol+2
        sty scol+4
        sty scol+8
        ldx #NMOULD-1
.v      lda os,x
        beq .nv
        cmp #3
        beq .flat
        lda dark
        beq .f
        lda clock
        lsr
        lsr
        lsr
        and #2
        clc
        adc #2
        bne .f
.flat   lda clock
        and #2
        beq .nv
        lda #0
.f      clc
        adc #F_MOULD
        ldy b_spr,x
        jsr two
.nv     dex
        bpl .v
        lda #%11101010
        sta s7_mc
        ldx #EGG
        lda os,x
        beq .nosp
        ldy #8
        lda clock
        lsr
        lsr
        and #3
        cmp #3
        bne +
        lda #1
+       clc
        adc #F_EGG
        bne .seven
.nosp   inx
        lda os,x
        beq .rv
        ldy #7
        lda #F_SPLAT
.seven  sty s7_col
        pha
        jsr place
        pla
        ldx #7
        jmp vspr
.rv     rts
b_spr   !byte 2,4,8

        !zone z_ylib {
        !source "src/ylib.asm"
        }
        !zone z_vlib {
        !source "src/vlib.asm"
        }
        !source "build/frid_tiles.inc"
        !if * > $c000 { !error "too long: the refrigerator" }
!warn "fridge ends at ", *
