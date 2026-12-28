; ---------------------------------------------------------------- the server corner, group 12. Assembled by itself for OVL ($b000).
; lv_kind 20: three machines have lost their plugs. Carry each one to the socket of its colour. A live socket crackles now and then: wait, or jump on the red
; switch, then everything is off for a while, the fans too. The wind of the fans lifts him. Bugs walk on the machines. Picture tools/server.py, sprites
; tools/srvspr.py
        !to "build/srv.bin", plain
        !source "build/srvmain.inc"
        !source "build/srv_frames.inc"
NOTHINGS = 1
NBUG    = 4
OFFTIME = 240                   ; frames / 2
        * = OVL
        jmp vload
        jmp vleave
        jmp vinit
        jmp vframe
        jmp vdraw
        jmp minit2
        jmp music2
P_SPR   = 4                     ; place in the list at PACKED

vinit   lda #3
        jsr vclear
        ldx #NBUG-1
-       lda b_y,x
        sta oy,x
        lda b_x0,x
        jsr putbug
        dex
        bpl -
        ldx #2
        lda #255
-       sta sf,x
        sta df,x
        dex
        bpl -
        ldx #1                  ; where the two characters of the wind are
-       lda t0_c
        cpx #0
        beq +
        lda t1_c
+       sta tmp
        lda #0
        asl tmp
        rol
        asl tmp
        rol
        asl tmp
        rol
        adc #>CHARS
        sta w_hi,x
        lda tmp
        sta w_lo,x
        dex
        bpl -
        rts
; bug x starts at a half pixels
putbug  asl
        sta ox,x
        lda #0
        rol
        sta oxh,x
        lda #1
        sta os,x
        rts
;             on B, C, A, the floor: line, how far they walk in half pixels
b_y     !byte 35,91,131,163
b_x0    !byte 90,44,60,60
b_min   !byte 50,14,50,46
b_max   !byte 98,90,94,106
b_gone  !byte 108,108,176,176

v_vars
ouch    !byte 0
ox      !fill 4,0
oxh     !fill 4,0
oy      !fill 4,0
oyf     !fill 4,0
ovf     !fill 4,0
ovl     !fill 4,0
od      !fill 4,0               ; 0 right, 2 left
os      !fill 4,0               ; 0 none, 1 walks, 2 on its back, 3 dead, 4 looks round
ot      !fill 4,0
pst     !fill 3,0               ; plugs: 0 lies there, 1 in his mouth, 2 in its socket
sf      !fill 3,0               ; what is shown of sockets and displays
df      !fill 3,0
carry   !byte 0                 ; plug + 1
pw      !byte 0                 ; 0 = there is power, otherwise frames / 2 until it comes back
pgr     !byte 0
live    !byte 0
rnd     !byte 0
v_end
w_lo    !byte 0,0
w_hi    !byte 0,0

vframe  lda #0
        sta ouch
        jsr power
        jsr wind
        jsr draft
        jsr plugs
        jsr sockets
        jsr shows
        jsr bugs
        lda ouch                ; he loses what he carries
        beq +
        lda safe
        bne +
        jsr loses
+       jmp vhurt

; ---------------------------------------------------------------- the red switch, and the power that comes back by itself
power   lda pw
        beq .on
        lda clock
        and #1
        bne .on
        dec pw
        beq .back
        lda pw
        cmp #30                 ; soon it is back
        bcs .on
        and #7
        bne .on
        lda #9
        jsr startsfx
.on     lda ground
        beq .rp
        lda pgr
        bne .rp
        lda yl
        cmp #21*8-21
        bne .rp
        lda xh
        bne .rp
        lda xl
        cmp #18
        bcc .rp
        cmp #48
        bcs .rp
        lda pw
        bne .back
        lda #OFFTIME
        sta pw
        lda #T_swoff
        jsr .sw
        lda #6                  ; dark: blue
        ldx #11
        jsr .light
        lda #0
        jsr wfill
        lda #11
        jmp .snd
.back   lda #0
        sta pw
        lda #T_swon
        jsr .sw
        lda #15
        ldx #12
        jsr .light
        lda #1
        jsr wfill
        lda #8
.snd    cmp #11
        bne +
        lda #10
+       jmp startsfx
.sw     ldx #4
        ldy #20
        jmp block
.light  sta lv_bg
        stx lv_bg+2
.rp     rts

; ---------------------------------------------------------------- the wind: two characters roll up, the fans turn
; a = 0 nothing, 1 as drawn
wfill   sta tmp
        ldx #1
.wx     lda w_lo,x
        sta ptr
        lda w_hi,x
        sta ptr+1
        ldy #7
-       lda tmp
        beq ++
        lda wa_b,y
        cpx #0
        beq ++
        lda wb_b,y
++      sta (ptr),y
        dey
        bpl -
        dex
        bpl .wx
        rts
wind    lda pw
        bne .rw
        ldx #1
.wr     lda w_lo,x
        sta ptr
        lda w_hi,x
        sta ptr+1
        ldy #0
        lda (ptr),y
        pha
-       iny
        lda (ptr),y
        dey
        sta (ptr),y
        iny
        cpy #7
        bne -
        pla
        sta (ptr),y
        dex
        bpl .wr
        lda clock
        and #3
        bne .rw
        lda clock
        lsr
        lsr
        and #1
        clc
        adc #T_fan0
        ldx #5
        ldy #2
        jsr block
        lda bln
        ldx #29
        ldy #2
        jmp block
.rw     rts

; is he in the wind? It carries him up, unless he holds down
draft   lda pw
        bne .rw
        lda joy
        and #2
        bne .rw
        lda xh
        bne .right
        lda xl
        cmp #28
        bcc .rw
        cmp #76
        bcs .right
        lda yl                  ; the left one blows down to the machine in the middle
        cmp #92
        bcs .rw
        bcc .in
.right  lda xl
        sec
        sbc #<222
        tay
        lda xh
        sbc #>222
        bne .rw
        cpy #46
        bcs .rw
.in     lda ground
        beq +
        lda #0
        sta ground
        sta vyf
        lda #$ff
        sta vyl
        lda #7
        jmp startsfx
+       lda yl                  ; under the fan he hangs in the air
        cmp #27
        bcs +
        lda #0
        sta vyf
        sta vyl
        rts
+
        lda vyf
        sec
        sbc #90
        sta vyf
        lda vyl
        sbc #0
        sta vyl
        bpl .rw
        cmp #$fe
        bcs .rw
        lda #$fe
        sta vyl
        lda #0
        sta vyf
        rts

; ---------------------------------------------------------------- the loose plugs: takes one in his mouth
; is he at column tmp2 / 4 (its middle in half pixels), row y? carry clear = yes
at      sty tmp
        jsr half
        cmp #11
        bcs .rat
        lda tmp
        asl
        asl
        asl
        sec
        sbc #6
        sec
        sbc yl
        bcs +
        eor #$ff
        adc #1
+       cmp #14
.rat    rts
plugs   lda carry
        bne .rpl
        ldx #2
.p      lda pst,x
        bne .np
        lda ho_c,x
        asl
        asl
        adc #4
        sta tmp2
        ldy ho_r,x
        jsr at
        bcs .np
        inc pst,x
        txa
        clc
        adc #1
        sta carry
        lda #T_wall1
        jsr .there
        lda #1
        jmp gets
.np     dex
        bpl .p
.rpl    rts
.there  pha
        lda ho_r,x
        tay
        lda ho_c,x
        sta tmp
        pla
        stx tmp2
        ldx tmp
        jsr block
        ldx tmp2
        rts
loses   ldx carry
        beq .rpl
        dex
        lda #0
        sta carry
        sta pst,x
        lda mul7,x
        clc
        adc #T_pl0
        jmp .there
mul7    !byte 0,7,14

; ---------------------------------------------------------------- the sockets: quiet, crackling, or with the plug in
sockets ldx #2
.s      lda pst,x
        cmp #2
        bne +
        lda #3
        bne .pic
+       lda #0
        sta live
        lda pw
        beq +
        lda #0                  ; no power: quiet
        beq .pic
+       lda clock
        clc
        adc phase_,x
        cmp #96
        bcs .rest
        inc live
        lsr                     ; it crackles
        lsr
        and #1
        adc #1
        bne .pic
.rest   cmp #226                ; soon: blinks
        lda #0
        bcc .pic
        lda clock
        and #8
        beq .pic
        lda #1
.pic    cmp sf,x
        beq .same
        sta sf,x
        clc
        adc mul7,x
        adc #T_so00
        pha
        ldy so_r,x
        lda so_c,x
        sta tmp
        pla
        stx tmp2
        ldx tmp
        jsr block
        ldx tmp2
.same   lda pst,x
        cmp #2
        beq .ns
        lda so_c,x
        asl
        asl
        adc #4
        sta tmp2
        ldy so_r,x
        iny
        jsr at
        bcs .ns
        lda live
        beq .safe
        lda #1
        sta ouch
        bne .ns
.safe   txa
        clc
        adc #1
        cmp carry
        bne .ns
        lda #2                  ; in with it
        sta pst,x
        lda #0
        sta carry
        lda #5
        jsr gets
        txa
        pha
        jsr found
        pla
        tax
.ns     dex
        bmi *+5
        jmp .s
        rts
phase_  !byte 0,90,170

; ---------------------------------------------------------------- the displays: sad in the colour of the plug, dark, or happy
shows   ldx #2
.d      lda pw
        beq +
        lda #T_dark
        bne .sh
+       lda pst,x
        cmp #2
        beq .fine
        lda #T_sad0
.k      clc
        adc mul7,x
        bne .sh
.fine   lda clock
        and #64
        beq +
        lda #T_ok0
        bne .k
+       lda clock
        lsr
        lsr
        lsr
        and #1
        clc
        adc #T_sw0
.sh     cmp df,x
        beq .nd
        sta df,x
        pha
        ldy u_row,x
        lda u_col,x
        sta tmp
        pla
        stx tmp2
        ldx tmp
        jsr block
        ldx tmp2
.nd     dex
        bpl .d
        rts

; ---------------------------------------------------------------- bugs. A bark puts them on their backs, and then he can kick them out
bugs    ldx #NBUG-1
.b      lda os,x
        beq .none
        jsr bug
.nb     dex
        bpl .b
        rts
.none   lda clock
        and #3
        bne .nb
        dec ot,x
        bne .nb
        lda b_y,x               ; a new one, at the end that is further away
        sta oy,x
        lda b_min,x
        clc
        adc b_max,x
        ror
        sta tmp2
        jsr half
        lda b_min,x
        bcs +
        lda b_max,x
+       jsr putbug
        lda #0
        sta od,x
        beq .nb

bug     cmp #3
        bne .lives
        jsr drop
        lda oy,x
        cmp b_gone,x
        bcc +
        lda #0
        sta os,x
        lda #150
        sta ot,x
+       rts
.lives  cmp #1
        beq .walks
        dec ot,x                ; on its back, or looks round
        bne .meet
        lda #1
        sta os,x
        bne .meet
.walks  lda pw                  ; faster in the dark
        bne +
        lda clock
        and #1
        beq .meet
+       lda #1
        jsr movex
        lda oxh,x
        lsr
        lda ox,x
        ror
        ldy od,x
        bne .l
        cmp b_max,x
        bcc .meet
        bcs .turn
.l      cmp b_min,x
        bcs .meet
.turn   lda od,x
        eor #2
        sta od,x
        lda #4
        sta os,x
        lda #30
        sta ot,x
.meet   jsr meets
        tay
        beq .rb
        cpy #3
        beq .flip
        cpy #2
        bne .dies
        lda os,x
        cmp #2
        beq .dies
        lda #1
        sta ouch
.rb     rts
.flip   lda #2
        sta os,x
        lda #200
        sta ot,x
        rts
.dies   lda #3
        sta os,x
        lda #<-500
        sta ovf,x
        lda #>-500
        sta ovl,x
        lda #0
        sta oyf,x
        lda #4
        jsr startsfx
        lda #3
        ldy #3
        jmp score

; ---------------------------------------------------------------- sprites, after draw
vdraw   jsr vblack
        lda #5
        sta scol+2
        sta scol+4
        sta scol+8
        sta scol+10
        ldx #NBUG-1
.v      ldy os,x
        beq .nv
        lda #8
        cpy #2
        beq .kick
        cpy #3
        beq .kick
        cpy #4
        beq .feet0
        lda clock
        lsr
        lsr
        and #2
        bpl .dirs
.feet0  lda #0
.dirs   ldy od,x
        beq .f
        clc
        adc #4
        bne .f
.kick   lda clock
        lsr
        lsr
        and #2
        clc
        adc #8
.f      clc
        adc #F_BUG
        ldy b_spr,x
        jsr two
.nv     dex
        bpl .v
        ldx carry
        beq .rv
        lda pl_col-1,x
        sta s7_col
        lda #%11101010
        sta s7_mc
        lda yl
        clc
        adc #50
        sta py
        lda dir
        beq +
        lda xl
        sec
        sbc #18
        sta px
        lda xh
        sbc #0
        sta pxh
        lda #F_PLUG+1
        bne ++
+       lda xl
        clc
        adc #18
        sta px
        lda xh
        adc #0
        sta pxh
        lda #F_PLUG
++      ldx #7
        jmp vspr
.rv     rts
b_spr   !byte 2,4,8,10

        !zone z_ylib {
        !source "src/ylib.asm"
        }
        !zone z_vlib {
        !source "src/vlib.asm"
        }
        !source "build/srv_tiles.inc"
        !if * > $c000 { !error "too long: the server corner" }
!warn "server ends at ", *
