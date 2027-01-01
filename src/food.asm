; ---------------------------------------------------------------- the food cellar, group 15. Assembled by itself for OVL ($b000).
; lv_kind 23: shelves with home-made beer and wine. Two bottles (violet labels) can be stood on: they shake, the cork goes and the foam lifts him to the upper shelf.
; The bottle that lies down shoots its cork along the lower shelf, the champagne shoots one up that bounces about. A ghost lives in the bottle with the blue label: it
; comes when he turns his back, hides its eyes when he looks, a bark sends it home, the cloud (or a jump) is the end of it. Two ordinary mice.
; Picture tools/food.py, sprites tools/foospr.py, music tools/tracks.py (Bellman)
        !to "build/food.bin", plain
        !source "build/foodmain.inc"
        !source "build/food_frames.inc"
NOTHINGS = 1
SHOT    = 0                     ; objects: the cork that flies along the shelf
CHAMP   = 1                     ; the one that bounces
GHOST   = 2
NOBJ    = 3
LCOL0   = 10                    ; the two bottles that lift, their neck
LCOL1   = 27
LROW    = 13
FULL    = 34                    ; how high the foam gets
        * = OVL
        jmp vload
        jmp vleave
        jmp vinit
        jmp vframe
        jmp vdraw
        jmp tr_init
        jmp tr_play
P_SPR   = 4                     ; place in the list at PACKED
t_tempo !byte 11

vinit   lda #3
        jsr vclear
        lda #0
        sta mgone
        sta mgone+1
        lda #100
        sta lt
        lda #180
        sta lt+1
        sta ot+SHOT
        lda #120
        sta ot+CHAMP
        lda #60
        sta ot+GHOST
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
os      !fill NOBJ,0            ; corks: 0 waits, 1 shakes, 2 flies. The ghost: 0 in its bottle, 1 about, 2 goes home, 3 going, 4 gone
ot      !fill NOBJ,0
ls      !fill 2,0               ; lifting bottles: 0 rest, 1 shakes, 2 up, 3 stays, 4 down
lt      !fill 2,0
lh      !fill 2,0               ; height of the foam
rid     !byte 0                 ; he stands on 1 or 2
li      !byte 0
pgr     !byte 0
rnd     !byte 0
v_end

vframe  lda #0
        sta ouch
        ldx #1
-       stx li
        jsr lift
        ldx li
        jsr ride
        ldx li
        dex
        bpl -
        jsr shot
        jsr champ
        jsr ghost
        jmp vhurt

; ---------------------------------------------------------------- bottles with foam
lcol    !byte LCOL0,LCOL1
lmid    !byte LCOL0*4+4,LCOL1*4+4
lift    ldy ls,x
        bne .busy
        inx                     ; somebody on it: soon
        cpx rid
        beq .soon
        dex
        lda clock
        and #1
        bne .r1
        dec lt,x
        bne .r1
        beq .shake
.soon   dex
.shake  lda #1
        sta ls,x
        lda #44
        sta lt,x
.r1     rts
.busy   dey
        bne .up
        dec lt,x                ; shakes
        beq .pop
        lda lt,x
        and #3
        bne .r1
        lda lt,x
        lsr
        lsr
        and #1
        clc
        adc #T_li1
        bne .neck
.pop    lda #2
        sta ls,x
        lda #13
        jsr startsfx
        lda #7
        jsr startsfx
        lda #T_li3
.neck   ldy #LROW
        pha
        lda lcol,x
        tax
        pla
        jmp block
.up     dey
        bne .stay
        lda clock
        and #1
        bne .r1
        lda lh,x
        clc
        adc #2
        sta lh,x
        cmp #FULL
        bcc +
        inc ls,x
        lda #90
        sta lt,x
+       jmp piece
.stay   dey
        bne .down
        dec lt,x
        bne .r1
        inc ls,x
.r2     rts
.down   lda clock
        and #3
        bne .r2
        lda lh,x
        tay
        sec
        sbc #2
        sta lh,x
        and #7
        beq .gone
        jmp piece
.gone   tya                     ; the row where it was
        jsr row
        lda #T_none
        jsr put
        ldx li
        lda lh,x
        bne .r2
        sta ls,x
        lda #190
        sta lt,x
        lda #T_li0              ; 0: no branch here
        jmp .neck
; the topmost piece of the foam of bottle x
piece   lda lh,x
        jsr row
        lda lh,x
        sec
        sbc #1
        and #7
        lsr
        clc
        adc #T_fo0
put     pha
        lda lcol,x
        tax
        pla
        jmp block
row     sec                     ; height a -> y = row
        sbc #1
        lsr
        lsr
        lsr
        eor #$ff
        clc
        adc #LROW               ; 12 - a
        tay
        rts

; on top of it (as the lifters of src/cellar.asm)
ride    lda #LROW*8
        sec
        sbc lh,x
        sta ltop
        lda lmid,x
        sta tmp2
        inx
        cpx rid
        beq .on
        lda rid
        ora ground
        bne .rr
        lda joy
        and #2
        bne .rr
        lda vyl
        bmi .rr
        lda ltop
        clc
        adc #4
        cmp oldfeet             ; was above it
        bcc .rr
        lda yl
        clc
        adc #22
        cmp ltop                ; and is not now
        bcc .rr
        jsr half
        cmp #9
        bcs .rr
        stx rid
        bcc .stands
.on     lda vyl
        ora vyf
        bne .off
        jsr half
        cmp #10
        bcs .off
.stands lda ltop
        sec
        sbc #21
        sta yl
        lda #0
        sta yf
        sta vyf
        sta vyl
        lda #1
        sta ground
.rr     rts
.off    lda #0
        sta rid
        rts
ltop    !byte 0

; ---------------------------------------------------------------- the bottle that lies: its cork trembles, then it is a cannon
MOUTH   = 33*8
shot    ldx #SHOT
        lda os,x
        bne .tremb
        lda clock
        and #1
        bne .rr
        dec ot,x
        bne .rr
        inc os,x
        lda #60
        sta ot,x
        lda #113
        sta oy,x
        lda #2
        sta od,x
        lda #T_ly1
        bne .lies
.tremb  cmp #2
        beq .flies
        lda clock
        and #2
        clc
        adc #<(MOUTH-7)
        sta ox,x
        lda #>(MOUTH-7)
        adc #0
        sta oxh,x
        dec ot,x
        bne .rr
        inc os,x
        lda #13
        jmp startsfx
.flies  lda #4
        jsr movex
        lda oxh,x
        bne .hits
        lda ox,x
        cmp #14
        bcs .hits
        lda #0
        sta os,x
        lda #130
        sta ot,x
        lda #T_ly0
.lies   ldx #33
        ldy #15
        jmp block
.hits   jsr dist
        lda tmp
        cmp #13
        bcs .rs
        lda tmp2
        cmp #13
        bcs .rs
        lda #1
        sta ouch
.rs     rts

; ---------------------------------------------------------------- the champagne
CHCOL   = 18
CHROW   = 6
champ   ldx #CHAMP
        lda os,x
        bne .chs
        lda clock
        and #1
        bne .rs
        dec ot,x
        bne .rs
        inc os,x
        lda #50
        sta ot,x
.rc     rts
.chs    cmp #2
        beq .bounc
        dec ot,x
        beq .bang
        lda ot,x
        and #3
        bne .rc
        lda ot,x
        lsr
        lsr
        and #1
        clc
        adc #T_ch1
        bne .chn
.bang   inc os,x
        lda #4                  ; jumps
        sta ot,x
        lda #CHCOL*8-4
        sta ox,x
        lda #30
        sta oy,x
        lda #0
        sta oxh,x
        sta oyf,x
        sta ovf,x
        lda #$fd
        sta ovl,x
        jsr fromhim
        lda od,x
        eor #2
        sta od,x
        lda #13
        jsr startsfx
        lda #T_ch3
.chn    ldx #CHCOL
        ldy #CHROW
        jmp block
.bounc  lda #2
        jsr movex
        lda oxh,x
        beq .cl
        lda ox,x
        cmp #<280
        bcc .cy
        bcs .turn
.cl     lda ox,x
        cmp #17
        bcs .cy
.turn   lda od,x
        eor #2
        sta od,x
.cy     jsr falls
        bcs *+5
        jmp .hits
        lda #$fe
        sta ovl,x
        lda #15
        jsr startsfx
        dec ot,x
        beq *+5
        jmp .hits
        lda #0
        sta os,x
        lda #200
        sta ot,x
        lda #T_ch0
        bne .chn

; ---------------------------------------------------------------- the ghost of the bottle
HOMEX   = 28
HOMEY   = 22
ghost   ldx #GHOST
        ldy os,x
        beq .home
        dey
        beq .about
        dey
        beq .goes
        dey
        bne .rg
        dec oy,x                ; gone up in smoke
        dec ot,x
        bne .rg
        inc os,x
.rg     rts
.home   lda left                ; the last one: it shows itself wherever he is
        cmp #1
        beq +
        lda yl                  ; comes when he is up there
        cmp #70
        bcs .rg
+       lda clock
        and #1
        bne .rg
        dec ot,x
        bne .rg
        inc os,x
        lda #HOMEX
        sta ox,x
        lda #HOMEY
        sta oy,x
        lda #0
        sta oxh,x
        lda #12
        jmp startsfx
.goes   lda #0                  ; home again
        sta tx
        lda #2
        sta od,x
        lda clock
        and #3
        beq +
        lda #2
        jsr movex
+       lda #HOMEY
        jsr level
        lda oxh,x
        bne .rg
        lda ox,x
        cmp #HOMEX+2
        bcs .rg
        lda #0
        sta os,x
        lda #50                 ; two seconds
        sta ot,x
        rts
.about  lda yl
        cmp #100
        bcc +
        lda left                ; he has gone down: home, but the last one waits for him
        cmp #1
        bne .leave
        sta tx
        rts
+
        jsr fromhim             ; od = the side it is on
        lda od,x
        cmp dir
        beq .shy
        lda clock
        and #3
        beq .touch
        lda od,x                ; behind his back: nearer
        eor #2
        sta od,x
        lda #1
        jsr movex
        lda od,x
        eor #2
        sta od,x
        lda yl
        jsr level
        lda #0
        beq +
.shy    lda yl                  ; down to him all the same, but harmless
        jsr level
        lda #1
+       sta tx
.touch  jsr meets
        tay
        beq .rg2
        cpy #3
        beq .scared
        cpy #2
        beq .bites
        lda #3
        sta os,x
        lda #25
        sta ot,x
        lda #3
        jsr gets
        jmp found
.scared lda #12
        jsr startsfx
.leave  inc os,x
.rg2    rts
.bites  lda tx
        bne .rg2
        lda #1
        sta ouch
        rts
tx      !byte 0                 ; hides its eyes
; object x towards the line a, slowly
level   sta tmp
        lda clock
        and #1
        bne .rg2
        lda oy,x
        cmp tmp
        beq .rg2
        bcs +
        cmp #62                 ; not below the shelf
        bcs .rg2
        inc oy,x
        rts
+       dec oy,x
        rts

; ---------------------------------------------------------------- sprites, after draw
vdraw   jsr vblack
        lda #6
        sta scol+4
        lda #8
        sta scol+10
        sta s7_col
        lda #%11101010
        sta s7_mc
        ldx #SHOT
        lda os,x
        beq +
        jsr place
        ldx #11
        lda #F_CORK+1
        jsr vspr
+       ldx #CHAMP
        lda os,x
        cmp #2
        bne +
        jsr place
        lda clock
        lsr
        lsr
        and #1
        clc
        adc #F_CORK
        ldx #7
        jsr vspr
+       ldx #GHOST
        ldy os,x
        bne +
        lda clock               ; at home: it peeps out of its bottle now and then, so that everybody sees who lives there
        and #127
        cmp #45
        bcs .rv
        lda #HOMEX
        sta ox,x
        lda #HOMEY+4
        sta oy,x
        lda #0
        sta oxh,x
        sta od,x
        sta tx
+       cpy #4
        beq .rv
        cpy #3
        bne +
        lda clock
        and #2
        beq .rv
+       jsr place
        lda od+GHOST
        cpy #2
        bne +
        lda #0
+       sta tmp
        lda clock
        lsr
        lsr
        lsr
        and #1
        clc
        adc tmp
        cpy #1
        bne +
        ldy tx
        beq +
        lda #4
+       clc
        adc #F_GHOST
        ldx #5
        jmp vspr
.rv     rts

        !zone z_ylib {
        !source "src/ylib.asm"
        }
        !zone z_vlib {
        !source "src/vlib.asm"
        }
        !zone z_tracks {
        !source "src/tracks.asm"
        }
        !source "build/tune_noak.inc"
        !source "build/food_tiles.inc"
        !if * > $c000 { !error "too long: the food cellar" }
!warn "food ends at ", *
