; ---------------------------------------------------------------- the shrimp tank, group 10. Assembled by itself for OVL ($b000) and PART2 ($c900), like src/bed.asm.
; lv_kind 16 the tank: flatworms that split in two, shrimps, the glass cleaner. 17 the cave: dark until the lamps are lit, hydras, cyclopes.
; 18 the lair of the dragonfly nymph. Pictures tools/aqua.py, sprites tools/aquaspr.py, tune src/aquatune.asm
        !to "build/aqua.bin", plain
        !source "build/aquamain.inc"
        !source "build/aqua_frames.inc"
NOTHINGS = 1
px      = $30
pxh     = $31
py      = $32
DIGCOL  = 36
        * = OVL
        jmp vload
        jmp vleave
        jmp vinit
        jmp vframe
        jmp vdraw
        jmp aqua_init
        jmp aqua

P_SPR   = 8                     ; places in the list at PACKED
P_PART2 = 10
BIG_    = 4                     ; the cleaner or the nymph
HELP    = 5                     ; a place to measure from

vload   lda #>YSPR
        ldx #>YSAVE
        jsr copy9
        ldy #P_SPR
        lda #>YSPR
        jsr blob
        ldy #P_PART2
        lda #>PART2
        jmp blob
vleave  lda #0
        sta $d027
        sta $d029
        sta $d02b
        sta s7_exp
        sta $d417
        lda #15
        sta $d418
        lda #%01101010
        sta s7_mc
        lda #>YSAVE
        ldx #>YSPR
        jmp copy9

vinit   lda #1
        sta door                ; a lost life unpacks the picture again
        sta mgone
        sta mgone+1
        ldx #v_end-v_vars-1
        lda #0
-       sta v_vars,x
        dex
        bpl -
        sta s7_exp
        lda #250
        sta air
        lda #255
        sta shown
        ldx lv_kind
        lda nitems
        clc
        adc k_more-16,x
        sta left
        cpx #17
        beq +
        bcs ++
        jmp tankinit
+       jmp caveinit
++      jmp lairinit
k_more  !byte NWORM*2,NLMP+2,1

v_vars
ouch    !byte 0
ox      !fill 6,0
oxh     !fill 6,0
oy      !fill 6,0
od      !fill 6,0               ; 0 right, 2 left
os      !fill 6,0               ; worms: 0 gone, 1 big, 2 small, 3 on its way out
ot      !fill 6,0
air     !byte 0
shown   !byte 0
tocome  !byte 0
rt      !byte 0
rnd     !byte 0
paid    !byte 0
cdir    !byte 0                 ; the cleaner
sc_     !fill 4,0               ; the shrimps: column, row, 0 right 1 left, alive, steps of its dash, tired after it
sr_     !fill 4,0
sd_     !fill 4,0
sa_     !fill 4,0
sj_     !fill 4,0
sw_     !fill 4,0
lit     !fill 5,0               ; the lamps of the cave
wave    !byte 0                 ; rows of light still to come
wavel   !byte 0
fog     !byte 0
allrow  !byte 0
hs_     !fill 4,0               ; the hydras: what they show, time
ht_     !fill 4,0
bs      !byte 0                 ; the nymph: 0 stalks, 1 aims, 2 strikes, 3 stuck, 4 back, 5 hit, 6 dead
bt      !byte 0
bhp     !byte 0
arm     !byte 0
csec    !byte 0                 ; (src/ylib.asm wants these two)
nth     !byte 0
v_end
        !if v_end-v_vars > 128 { !error "too many variables" }

vframe  lda #0
        sta ouch
        jsr breathe
        lda won
        bne .r
        lda lv_kind
        cmp #17
        beq .cave
        bcs .lair
        jsr worms
        jsr shrimps
        jsr cleaner
        jmp .end
.cave   jsr glow
        jsr light
        jsr hydras
        jsr cyclops
        jmp .end
.lair   jsr glow
        jsr nymph
.end    lda ouch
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
; everything that glows gets brighter and darker
glow    lda clock
        lsr
        lsr
        lsr
        lsr
        and #7
        tax
        lda g_col,x
        sta lv_bg+2
        sta lv_bg+5
        rts
g_col   !byte 13,13,13,3,5,5,3,13

; what kind of cell is at a = x, pxh = x high, y = line? -> a, z
cellat  sta tmp
        tya
        lsr
        lsr
        lsr
        tay
        lda rowlo,y
        sta ptr
        lda rowhi,y
        sta ptr+1
        lda pxh
        lsr
        lda tmp
        ror
        lsr
        lsr
        tay
        lda (ptr),y
        rts

; ---------------------------------------------------------------- air for 25 seconds. New air in the bubbles and at the surface
METER   = SCREEN+2*40+18
breathe lda xl
        clc
        adc #12
        tax
        lda xh
        adc #0
        sta pxh
        lda yl
        clc
        adc #10
        tay
        txa
        jsr cellat
        and #4
        bne .fresh
        lda swim
        beq .fresh
        lda won
        bne .shows
        lda clock
        and #7
        beq +                   ; three frames in sixteen
        lda clock
        and #15
        cmp #4
        bne .shows
+       lda air
        beq .out
        dec air
        cmp #60
        bcs .shows
        and #15                 ; it is running out
        bne .shows
        lda #8
        jsr startsfx
        jmp .shows
.out    inc ouch
        bne .shows
.fresh  lda air
        cmp #245
        bcs .shows
        clc
        adc #4
        sta air
        and #63
        cmp #4
        bcs .shows
        lda #13
        jsr startsfx
.shows  lda air
        beq +
        lsr
        lsr
        lsr
        lsr
        lsr
        clc
        adc #1
+       cmp shown
        beq .rb
        sta shown
        ldy lv_kind
        lda a_on-16,y
        sta tmp
        lda a_off-16,y
        sta tmp2
        ldy #7
-       lda tmp
        cpy shown
        bcc +
        lda tmp2
+       sta METER,y
        lda #8+3
        ldx shown
        cpx #3
        bcs +
        lda #8+2
+       sta METER+$d800-SCREEN,y
        dey
        bpl -
.rb     rts

; ---------------------------------------------------------------- 20: the flatworms. A big one in the cloud becomes two small ones
NWORM   = 3
tankinit
        lda #NWORM
        sta tocome
        lda #60
        sta rt
        lda #1
        sta os+BIG_
        sta cdir                ; the cleaner begins on the right
        lda #CLX1
        sta ox+BIG_
        lda #60
        sta oy+BIG_
        ldx #3
-       lda s_col,x
        sta sc_,x
        lda s_row,x
        sta sr_,x
        txa
        and #1
        sta sd_,x
        lda #1
        sta sa_,x
        dex
        bpl -
        rts
s_col   !byte 17,21,34,8
s_row   !byte 20,18,11,14

worms   lda rt
        beq +
        dec rt
        jmp .all
+       lda tocome
        beq .all
        lda #2                  ; room for one more, and for its half?
        ldx #3
-       ldy os,x
        beq +
        clc
        adc #1
        cpy #1
        bne +
        adc #0                  ; (carry is set)
+       dex
        bpl -
        cmp #5
        bcs .all
        ldx #0
-       lda os,x
        beq +
        inx
        bne -
+       dec tocome
        inc os,x                ; a new one at the side where he is not
        lda #250
        sta rt
        lda #50
        sta ot,x
        jsr hat
        and #63
        clc
        adc #60
        sta oy,x
        lda #0
        sta oxh,x
        sta od,x
        jsr half
        cmp #80
        lda #32
        bcs +
        lda #2
        sta od,x
        lda #1
        sta oxh,x
        lda #<290
+       sta ox,x
.all    ldx #3
-       lda os,x
        beq +
        jsr worm
+       dex
        bpl -
        rts
half    lda xh                  ; the middle of Amigo, in half pixels
        lsr
        lda xl
        ror
        clc
        adc #6
        rts

worm    cmp #3
        bne .lives
        dec oy,x                ; dead: floats up
        dec ot,x
        bne .rw
        lda #0
        sta os,x
.rw     rts
.lives  lda ot,x
        beq +
        dec ot,x
+       txa
        asl
        asl
        asl
        asl
        clc
        adc clock
        sta tmp
        and #63                 ; looks for him now and then
        bne .keeps
        sec
        lda ox,x
        sbc xl
        lda oxh,x
        sbc xh
        lda #0
        bcc +
        lda #2
+       sta od,x
.keeps  lda tmp
        and #1
        beq .moves
        ldy os,x                ; the small ones are faster
        dey
        beq .updown
        lda tmp
        and #2
        beq .updown
.moves  lda #1
        jsr movex
        lda oxh,x
        beq +
        lda ox,x
        cmp #<294
        bcc .updown
        lda #2
        bne .turn
+       lda ox,x
        cmp #28
        bcs .updown
        lda #0
.turn   sta od,x
.updown lda clock
        ldy os,x
        dey
        bne +
        lsr
        bcs .meets
+       lsr
        bcs .meets
        lda oy,x
        cmp yl
        beq .meets
        bcs .upw
        cmp #150
        bcs .meets
        inc oy,x
        bne .meets
.upw    cmp #42
        bcc .meets
        dec oy,x
.meets  lda ot,x                ; just born or just split: nothing happens yet
        bne .rw2
        jsr ingas
        bcs split
        jsr dist
        lda tmp
        cmp #15
        bcs .rw2
        lda tmp2
        cmp #10
        bcs .rw2
        inc ouch
.rw2    rts
; worm x has been hit
split   lda os,x
        cmp #1
        beq .two
        lda #3
        sta os,x
        lda #40
        sta ot,x
        lda #3
        jsr startsfx
        lda #3
        ldy #3
        jsr score
        jmp found
.two    lda #2
        sta os,x
        lda #45
        sta ot,x
        lda #0
        sta od,x
        ldy #3
-       lda os,y
        beq +
        dey
        bpl -
        rts
+       lda #2
        sta os,y
        sta od,y
        lda #45
        sta ot,y
        lda ox,x
        sta ox,y
        lda oxh,x
        sta oxh,y
        lda oy,x
        sec
        sbc #7
        sta oy,y
        clc
        adc #14
        sta oy,x
        lda #4
        jsr startsfx
        lda #2
        ldy #3
        jmp score

; ---------------------------------------------------------------- the shrimps, two cells each. They walk about and dash away backwards when somebody comes
shrimps lda open                ; everything found: 500 points for each that is left
        beq +
        lda paid
        bne +
        inc paid
        ldx #3
-       lda sa_,x
        beq ++
        lda #5
        ldy #3
        jsr score
++      dex
        bpl -
+       lda clock               ; one of them in each frame
        and #3
        tax
        lda sa_,x
        bne +
        rts
+       lda sc_,x               ; its middle, in the usual measure
        asl
        asl
        asl
        sta ox+HELP
        lda #0
        rol
        sta oxh+HELP
        lda sr_,x
        asl
        asl
        asl
        sec
        sbc #6
        sta oy+HELP
        lda sw_,x
        beq +
        dec sw_,x
+       lda sj_,x
        beq .looks
        dec sj_,x               ; a dash: the tail first
        lda sd_,x
        eor #1
        jsr step
        bcc +
        lda sj_,x               ; something in the way: up or down
        and #1
        clc
        adc #2
        jsr step
+       jmp shdraw
.looks  txa
        pha
        ldx #HELP
        jsr dist
        pla
        tax
        lda tmp
        cmp #34
        bcs .safe1
        lda tmp2
        cmp #26
        bcs .safe1
        sec                     ; looks at Amigo
        lda ox+HELP
        sbc xl
        lda oxh+HELP
        sbc xh
        lda #0
        rol
        jmp .dash
.safe1  ldy #3                  ; a worm?
.w      lda os,y
        beq .wn
        cmp #3
        beq .wn
        lda oy,y
        sec
        sbc oy+HELP
        bcs +
        eor #255
        adc #1
+       cmp #22
        bcs .wn
        sta tmp2
        sec
        lda ox,y
        sbc ox+HELP
        sta tmp
        lda oxh,y
        sbc oxh+HELP
        beq .right
        cmp #255
        bne .wn
        lda tmp
        eor #255
        cmp #30
        bcs .wn
        cmp #11
        bcc .eaten
        lda #1
        bne .dash
.right  lda tmp
        cmp #30
        bcs .wn
        cmp #11
        bcc .eaten
        lda #0
.dash   ldy sw_,x               ; it has to rest between two dashes
        bne .walk
        sta sd_,x
        lda #5
        sta sj_,x
        lda #9
        sta sw_,x
        jmp shdraw
.eaten  lda tmp2
        cmp #9
        bcs .wn
        lda sw_,x
        beq .wn
        lda #0
        sta sa_,x
        jsr shclear
        lda #4
        jmp startsfx
.wn     dey
        bpl .w
.walk   lda clock
        and #$1c                ; a step now and then
        bne shdraw
        lda sd_,x
        jsr step
        bcc shdraw
        lda sd_,x
        eor #1
        sta sd_,x
shdraw  jsr shcell
        lda #0
        sta tmp
        lda clock
        and #16
        beq +
        lda #2
        sta tmp
+       lda sd_,x
        beq +
        lda #4
        ora tmp
        sta tmp
+       txa
        pha
        ldx tmp
        lda sh_c,x
        sta (ptr),y
        lda #8+2
        sta (ptr3),y
        iny
        lda sh_c+1,x
        sta (ptr),y
        lda #8+2
        sta (ptr3),y
        pla
        tax
        rts
shclear jsr shcell
        lda #0
        sta (ptr),y
        iny
        sta (ptr),y
        rts
shcell  ldy sr_,x
        lda rowlo,y
        sta ptr
        sta ptr3
        lda rowhi,y
        clc
        adc #>(SCREEN-ATTR)
        sta ptr+1
        adc #$d8->SCREEN
        sta ptr3+1
        ldy sc_,x
        rts
; shrimp x one cell to a = 0 right, 1 left, 2 up, 3 down, if there is nothing but water. carry set = no
step    pha
        jsr shclear
        pla
        tay
        lda sc_,x
        sta tmp
        clc
        adc st_x,y
        sta sc_,x
        lda sr_,x
        sta tmp2
        clc
        adc st_y,y
        sta sr_,x
        cmp #7
        bcc .no
        jsr shcell
        lda (ptr),y
        iny
        ora (ptr),y
        bne .no
        clc
        rts
.no     lda tmp
        sta sc_,x
        lda tmp2
        sta sr_,x
        sec
        rts
st_x    !byte 1,-1,0,0
st_y    !byte 0,0,-1,1
sh_c    = tshar_c

; ---------------------------------------------------------------- the glass cleaner goes round, pushes Amigo away and squashes worms
CLX0    = 34
CLX1    = 228
CLY0    = 44
CLY1    = 122
cleaner ldx #BIG_
        lda clock
        and #1
        bne .there
        lda cdir
        bne +
        inc ox,x
        lda ox,x
        cmp #CLX1
        bcs .corner
        bcc .there
+       cmp #1
        bne +
        inc oy,x
        lda oy,x
        cmp #CLY1
        bcs .corner
        bcc .there
+       cmp #2
        bne +
        dec ox,x
        lda ox,x
        cmp #CLX0
        beq .corner
        bne .there
+       dec oy,x
        lda oy,x
        cmp #CLY0
        bne .there
.corner lda cdir
        clc
        adc #1
        and #3
        sta cdir
.there  lda ox,x                ; its middle
        clc
        adc #12
        sta ox+HELP
        lda #0
        adc #0
        sta oxh+HELP
        lda oy,x
        clc
        adc #10
        sta oy+HELP
        ldx #3                  ; a worm under it?
-       lda os,x
        beq +
        cmp #3
        beq +
        lda ot,x
        bne +
        lda oxh,x
        cmp oxh+HELP
        bne +
        lda ox,x
        sec
        sbc ox+HELP
        clc
        adc #16
        cmp #33
        bcs +
        lda oy,x
        sec
        sbc oy+HELP
        clc
        adc #14
        cmp #29
        bcs +
        jsr split
+       dex
        bpl -
        ldx #HELP
        jsr dist
        lda tmp
        cmp #31
        bcs .rc
        lda tmp2
        cmp #26
        bcs .rc
        cmp tmp
        bcs .vert
        sec                     ; to the side
        lda xl
        sbc ox+HELP
        lda xh
        sbc oxh+HELP
        bcs .pr
        lda #<-2
        ldy #>-2
        bne .push
.pr     lda #2
        ldy #0
.push   sta tmp
        lda xl
        pha
        lda xh
        pha
        clc
        lda xl
        adc tmp
        sta xl
        tya
        adc xh
        sta xh
        jsr solid
        pla
        tay
        pla
        bcc .rc
        sta xl
        sty xh
.rc     rts
.vert   lda yl
        pha
        cmp oy+HELP
        lda #2
        bcs +
        lda #<-2
+       clc
        adc yl
        sta yl
        lda #0
        sta vyf
        sta vyl
        jsr solid
        pla
        bcc .rc
        sta yl
        rts

; ---------------------------------------------------------------- sprites, after draw
vdraw   lda #%11111110          ; no black lines down here, except for the nymph
        sta s7_mc
        lda #0
        sta $d027
        lda lv_kind
        cmp #18
        bne +
        jmp drawnymph
+       ldx #3
-       lda lv_kind
        lsr
        lda #15                 ; the colour of the worms, of the cyclopes
        bcc +
        lda #3
+       sta $d029,x
        dex
        bpl -
        ldx #3
.d      lda os,x
        beq .dn
        lda ot,x                ; new, or just hit: blinks
        and #4
        bne .dn
        jsr place
        txa
        asl
        asl
        clc
        adc clock
        lsr
        lsr
        lsr
        pha
        and #7
        tay
        lda py
        clc
        adc wob,y
        sta py
        lda #F_CYC
        ldy lv_kind
        cpy #17
        beq +
        lda #F_WORM
        ldy os,x
        dey
        beq +
        lda #F_SMALL
+       sta tmp
        pla
        and #1
        asl
        adc tmp
        sta tmp
        lda od,x
        lsr
        clc
        adc tmp
        pha
        txa
        tay
        clc
        adc #2
        tax
        pla
        jsr spr
        tya
        tax
.dn     dex
        bpl .d
        lda lv_kind
        cmp #16
        bne .rd
        ldx #BIG_
        jsr place
        lda #3
        sta s7_col
        lda #255
        sta s7_exp
        lda #F_CLEAN
        ldx #7
        jmp spr
.rd     rts
wob     !byte 0,1,2,1,0,-1,-2,-1

; ---------------------------------------------------------------- the hydras: shut, they tremble, they reach out and burn
hydras  ldx #NHYD-1
.h      lda hyd_x,x             ; as an object, for the cloud and the distance
        asl
        asl
        asl
        sta ox+HELP
        lda #0
        rol
        sta oxh+HELP
        lda ox+HELP
        sec
        sbc #4
        sta ox+HELP
        bcs +
        dec oxh+HELP
+       lda hyd_y,x
        asl
        asl
        asl
        sec
        sbc #4
        sta oy+HELP
        inc ht_,x
        txa
        pha
        ldx #HELP
        jsr ingas
        pla
        tax
        bcc +
        lda #0                  ; stunned: shut for a while
        sta ht_,x
+       ldy #0
        lda ht_,x
        cmp #120
        bcc .hshow              ; shut
        cmp #145
        bcs .hopen
        and #4
        beq .hshow
        iny
        bne .hshow
.hopen   ldy #1
        and #8
        beq +
        iny
+       txa
        pha
        tya
        pha
        ldx #HELP
        jsr dist
        pla
        tay
        pla
        tax
        lda tmp
        cmp #17
        bcs .hshow
        lda tmp2
        cmp #17
        bcs .hshow
        inc ouch
.hshow  tya
        cmp hs_,x
        beq .hn
        sta hs_,x
        jsr hydraw
.hn     dex
        bmi .hx
        jmp .h
.hx     rts
hydraw  asl
        asl
        sta tmp
        ldy hyd_y,x
        lda rowlo,y
        sta ptr
        lda rowhi,y
        clc
        adc #>(SCREEN-ATTR)
        sta ptr+1
        ldy hyd_x,x
        stx tmp2
        ldx tmp
        lda hy_c,x
        sta (ptr),y
        iny
        lda hy_c+1,x
        sta (ptr),y
        tya
        clc
        adc #39
        tay
        lda hy_c+2,x
        sta (ptr),y
        iny
        lda hy_c+3,x
        sta (ptr),y
        ldx tmp2
        rts

; ---------------------------------------------------------------- the cyclopes swim in jerks, like the real ones
cyclops ldx #1
.c      lda os,x
        beq .cn
        cmp #3
        bne .alive
        dec oy,x
        dec ot,x
        bne .cn
        lda #0
        sta os,x
        beq .cn
.alive  jsr ingas
        bcs .got
        jsr dist
        lda tmp
        cmp #15
        bcs +
        lda tmp2
        cmp #13
        bcs +
        inc ouch
+       txa
        asl
        asl
        asl
        asl
        asl
        clc
        adc clock
        and #63
        beq .aims
        cmp #14
        bcs .cn
        jsr swimx
        jsr swimy
.cn     dex
        bmi +
        jmp .c
+       rts
.aims   sec                     ; at him
        lda ox,x
        sbc xl
        lda oxh,x
        sbc xh
        lda #0
        bcc +
        lda #2
+       sta od,x
        jmp .cn
.got    lda #3
        sta os,x
        lda #40
        sta ot,x
        lda #3
        jsr startsfx
        lda #3
        ldy #3
        jsr score
        jsr found
        jmp .cn
swimx   lda ox,x
        pha
        lda oxh,x
        pha
        lda #2
        jsr movex
        jsr orock
        pla
        tay
        pla
        bcc +
        sta ox,x
        tya
        sta oxh,x
+       rts
swimy   lda oy,x
        pha
        cmp yl
        beq ++
        lda #1
        bcc +
        lda #<-1
+       clc
        adc oy,x
        sta oy,x
++      jsr orock
        pla
        bcc +
        sta oy,x
+       rts
; object x in the rock? carry set = yes. The question is put with Amigo's own numbers
orock   lda xl
        pha
        lda xh
        pha
        lda yl
        pha
        lda ox,x
        sta xl
        lda oxh,x
        sta xh
        lda oy,x
        sta yl
        txa
        pha
        jsr solid
        pla
        tax
        pla
        sta yl
        pla
        sta xh
        pla
        sta xl
        rts

        !zone z_tune {
        !source "src/aquatune.asm"
        }
        !source "build/aquatune.inc"
        !zone z_ylib {
        !source "src/ylib.asm"
        }
        !source "build/aqua_tiles.inc"
        !if * > $c000 { !error "too long: the tank" }
!warn "tank, first part ends at ", *

PART2   = $c900
        * = PART2
; ---------------------------------------------------------------- 21: the cave. The picture is kept in the RAM under the KERNAL, black cells instead
COPY    = $e000-SCREEN          ; where it is, from the screen
caveinit
        lda #1
        sta os
        sta os+1
        lda #208
        sta ox
        lda #104
        sta oy
        lda #240
        sta ox+1
        lda #150
        sta oy+1
        ldx #3
-       lda h_first,x
        sta ht_,x
        dex
        bpl -
        ldx #3
.row    lda rowlo,x
        sta ptr
        sta ptr2
        sta ptr3
        lda rowhi,x
        sta ptr+1               ; what it is
        clc
        adc #>(SCREEN-ATTR)
        sta ptr3+1              ; the screen
        adc #>COPY
        sta ptr2+1
        ldy #39
-       lda (ptr3),y
        sta (ptr2),y            ; writes to the RAM
        lda (ptr),y
        cmp #8
        beq ++
        cmp #3
        beq .edge
        lda cdk0_c
        bne +
.edge   lda cdk1_c
+       sta (ptr3),y
++      dey
        bpl -
        lda ptr3+1
        clc
        adc #$d8->SCREEN
        sta ptr3+1
        ldy #39
-       lda (ptr),y
        cmp #8
        beq +
        lda #9
        sta (ptr3),y
+       dey
        bpl -
        inx
        cpx #25
        bne .row
        ldx #NLMP-1             ; a little light round everything that glows
-       lda lmp_x,x
        ldy lmp_y,x
        jsr small
        dex
        bpl -
        ldx #NHYD-1
-       lda hyd_x,x
        ldy hyd_y,x
        jsr small
        dex
        bpl -
        rts
h_first !byte 60,100,140,20
small   sta tmp
        sty tmp2
        txa
        pha
        ldx #11
-       lda tmp
        clc
        adc sm_x,x
        pha
        lda tmp2
        clc
        adc sm_y,x
        tay
        pla
        jsr show
        dex
        bpl -
        pla
        tax
        rts
sm_x    !byte 0,1,2,2,1,0,-1,-1,0,1,0,1
sm_y    !byte -1,-1,0,1,2,2,1,0,0,0,1,1
; shows cell a = column, y = row. Keeps x, tmp, tmp2
show    cpy #3
        bcc .rs
        cpy #25
        bcs .rs
        cmp #40
        bcs .rs
        pha
        lda rowlo,y
        sta ptr
        sta ptr2
        sta ptr3
        lda rowhi,y
        clc
        adc #>(SCREEN-ATTR)
        sta ptr+1
        adc #>COPY
        sta ptr2+1
        pla
        tay
        lda (ptr),y
        cmp cdk0_c
        beq +
        cmp cdk1_c
        bne .rs
+       sei
        lda #$35                ; look under the KERNAL
        sta $01
        lda (ptr2),y
        sta b_x
        lda #$36
        sta $01
        cli
        lda ptr+1               ; the colour is still in the level file
        sec
        sbc #>(SCREEN-COLSRC)
        sta ptr2+1
        clc
        adc #$d8->COLSRC
        sta ptr3+1
        lda (ptr2),y
        sta (ptr3),y
        lda b_x
        sta (ptr),y
.rs     rts

; what he has been close to stays visible, and the lamps light up everything round them
light   lda #4
        sta fogn                ; cells in this frame
-       ldx fog
        inx
        cpx #NFOG
        bcc +
        ldx #0
+       stx fog
        jsr half
        lsr
        lsr
        clc
        adc fg_x,x
        pha
        lda yl
        clc
        adc #10
        lsr
        lsr
        lsr
        clc
        adc fg_y,x
        tay
        pla
        jsr show
        dec fogn
        bne -
        lda wave
        beq .lamps
        dec wave
        lda wave                ; one row in every frame, from the middle
        lsr
        tax
        lda #6
        stx tmp2
        sec
        sbc tmp2
        sta tmp2                ; so far from the lamp: 0 - 6
        tax
        lda hw,x
        sta tmp                 ; half as wide as this
        ldx wavel
        lda wave
        lsr
        lda lmp_y,x
        bcc +
        adc tmp2
        sec
        sbc #1
        jmp ++
+       sec
        sbc tmp2
++      sta tmp2
        lda tmp
        asl
        tay
        iny
        sty cells
        lda lmp_x,x
        sec
        sbc tmp
        tax
-       ldy tmp2
        txa
        jsr show
        inx
        dec cells
        bne -
        rts
.lamps  ldx #NLMP-1
.l      lda lit,x
        bne .ln
        jsr half                ; close to it?
        sec
        sbc lmp_x,x
        sbc lmp_x,x
        sbc lmp_x,x
        sbc lmp_x,x
        clc
        adc #6
        cmp #20
        bcs .ln
        lda lmp_y,x
        asl
        asl
        asl
        sec
        sbc yl
        clc
        adc #14
        cmp #28
        bcs .ln
        inc lit,x
        stx wavel
        lda #14
        sta wave
        jsr yellow
        lda #3
        jsr startsfx
        lda #2
        ldy #3
        jsr score
        jmp found
.ln     dex
        bpl .l
        lda open                ; all is done: light everywhere
        beq .ra
        lda allrow
        cmp #44
        bcs .ra
        inc allrow
        lsr
        php
        clc
        adc #3
        sta tmp2
        ldx #0
        plp
        bcc +
        ldx #20
+       lda #20
        sta cells
-       ldy tmp2
        txa
        jsr show
        inx
        dec cells
        bne -
.ra     rts
yellow  ldy lmp_y,x
        lda rowlo,y
        sta ptr3
        lda rowhi,y
        clc
        adc #$d8->ATTR
        sta ptr3+1
        ldy lmp_x,x
        lda #8+7
        sta (ptr3),y
        iny
        sta (ptr3),y
        rts
fogn    !byte 0
cells   !byte 0
hw      !byte 9,9,9,8,7,6,4
NFOG    = 32
fg_x    !byte 0,1,0,-1,1,1,-1,-1,0,2,0,-2,1,2,2,1,-1,-2,-2,-1,0,3,-3,0,2,-2,2,-2,3,-3,3,-3
fg_y    !byte 0,0,1,0,1,-1,1,-1,-1,0,2,0,2,1,-1,-2,2,1,-1,-2,-2,0,0,3,2,2,-2,-2,1,1,-1,-1

; ---------------------------------------------------------------- 22: the dragonfly nymph. Its harpoon gets stuck in the rock: that is the moment
lairinit
        lda #1
        sta os+BIG_
        lda #3
        sta bhp
        lda #200
        sta ox+BIG_
        lda #70
        sta oy+BIG_
        lda #2
        sta od+BIG_
        lda #120
        sta bt
.ro     rts
nymph   ldx #BIG_
        lda os,x
        beq .ro
        lda bt
        beq +
        dec bt
+       lda bs
        asl
        tay
        lda b_do+1,y
        pha
        lda b_do,y
        pha
        rts
b_do    !word stalk-1,aim-1,strike-1,stuck-1,back-1,flees-1,dies-1

; it keeps at a distance and at his height
stalk   lda #0
        sta arm
        jsr faces
        lda clock
        and #1
        bne .st1
        lda oy,x
        cmp yl
        beq .st1
        lda #1
        bcc +
        lda #<-1
+       jsr bmovey
.st1    lda clock
        and #1
        beq .st2
        jsr far                 ; how far, in half pixels
        cmp #42
        bcc .away
        cmp #58
        bcc .st2
        lda #1
        jsr bforw
        jmp .st2
.away   lda #1
        jsr bback
.st2    lda bt
        bne btouch
        jsr dist
        lda tmp2
        cmp #9
        bcs btouch
        lda #1                  ; now!
        sta bs
        lda #30
        sta bt
        lda #9
        jsr startsfx
        ldx #BIG_
        bne btouch
aim     lda #8
        sta arm
        lda bt
        bne btouch
        lda #2
        sta bs
        lda #30
        sta bt
        lda #15
        jsr startsfx
        ldx #BIG_
btouch  jsr body                ; it hurts to touch it
        bcc +
        inc ouch
+       rts
; is Amigo at its body? carry set = yes
body    jsr far
        cmp #16
        bcs .bno
        jsr dist
        lda tmp2
        cmp #15
        bcs .bno
        sec
        rts
.bno    clc
        rts
; from its middle to his in half pixels -> a. carry of the last subtraction = side
far     lda oxh,x
        lsr
        lda ox,x
        ror
        clc
        adc #12
        sta tmp
        jsr half
        sec
        sbc tmp
        bcs +
        eor #255
        adc #1
+       rts
faces   lda oxh,x
        lsr
        lda ox,x
        ror
        clc
        adc #12
        sta tmp
        jsr half
        cmp tmp
        lda #0
        bcs +
        lda #2
+       sta od,x
        rts
bmovey  clc
        adc oy,x
        ldy oy,x
        sty py
        sta oy,x
        jsr brock
        bcc +
        lda py
        sta oy,x
+       rts
bback   pha                     ; a pixels backwards
        lda od,x
        eor #2
        sta od,x
        pla
        jsr bforw
        lda od,x
        eor #2
        sta od,x
        rts
bforw   ldy ox,x
        sty b_x
        ldy oxh,x
        sty b_x+1
        jsr movex
        jsr brock
        bcc +
        lda b_x
        sta ox,x
        lda b_x+1
        sta oxh,x
+       rts
b_x     !word 0
; its body in the rock? carry set = yes
brock   ldy #5
-       sty tmp2
        lda ox,x
        clc
        adc br_x,y
        sta tmp
        lda oxh,x
        adc #0
        sta pxh
        lda oy,x
        clc
        adc br_y,y
        tay
        lda tmp
        jsr cellat
        and #3
        cmp #3
        beq +                   ; carry is set
        ldy tmp2
        dey
        bpl -
        clc
+       rts
br_x    !byte 3,24,44,3,24,44
br_y    !byte 5,5,5,17,17,17

strike  lda #22
        sta arm
        lda #4
        jsr movex
        jsr tip
        lda ox+HELP
        clc
        adc #12
        tay
        lda oxh+HELP
        adc #0
        sta pxh
        bmi .sticks
        cmp #1
        bne +
        cpy #<312
        bcs .sticks
+       tya
        pha
        lda oy,x
        clc
        adc #10
        tay
        pla
        jsr cellat
        and #3
        cmp #3
        beq .sticks
        ldx #HELP
        jsr dist
        ldx #BIG_
        lda tmp
        cmp #16
        bcs .miss
        lda tmp2
        cmp #12
        bcs .miss
        inc ouch
.miss   lda bt
        bne +
.goback lda #4
        sta bs
        lda #26
        sta bt
+       jmp btouch
.sticks lda #3
        sta bs
        lda #190
        sta bt
        lda #10
        jmp startsfx
; the claw as an object
tip     lda od,x
        bne .tl
        lda ox,x
        clc
        adc #48
        sta ox+HELP
        lda oxh,x
        adc #0
        sta oxh+HELP
        jmp +
.tl     lda ox,x
        sec
        sbc #24
        sta ox+HELP
        lda oxh,x
        sbc #0
        sta oxh+HELP
+       lda oy,x
        sta oy+HELP
        rts

stuck   lda bt
        beq .goback
        lda ox,x                ; in the cloud, or he swims into it?
        clc
        adc #2
        sta ox+HELP
        lda oxh,x
        adc #0
        sta oxh+HELP
        lda oy,x
        sta oy+HELP
        ldx #HELP
        jsr ingas
        bcs .hit
        lda ox+HELP
        adc #20
        sta ox+HELP
        bcc +
        inc oxh+HELP
+       jsr ingas
        bcs .hit
        ldx #BIG_
        lda bt                  ; not when it has just run into him
        cmp #170
        bcs +
        lda safe
        bne +
        jsr body
        bcs .hit
+       rts
.hit    ldx #BIG_
        lda #60
        sta safe
        lda #4
        jsr startsfx
        lda #5
        ldy #3
        jsr score
        dec bhp
        beq .dead
        lda #5
        sta bs
        lda #50
        sta bt
        rts
.dead   lda #6
        sta bs
        lda #0
        sta arm
        lda #2                  ; 2000 more
        ldy #2
        jmp score

back    lda arm
        beq +
        dec arm
+       lda #1
        jsr bback
        lda bt
        beq .calm
        jmp btouch
.calm   lda #0
        sta bs
        jsr hat                 ; the angrier the sooner
        and #31
        ldy bhp
        clc
        adc b_wait-1,y
        sta bt
        rts
b_wait  !byte 15,40,65
flees   lda #0
        sta arm
        lda #2
        jsr bback
        lda bt
        beq .calm
        rts
dies    lda clock
        and #1
        bne +
        dec oy,x
        lda oy,x
        cmp #24
        bcs +
        lda #0
        sta os,x
        lda #3
        jsr startsfx
        jmp found
+       rts

rn_     rts
drawnymph
        ldx #BIG_
        lda os,x
        beq rn_
        lda #0
        sta $d029
        sta $d02b
        lda #5
        sta $d02a
        sta $d02c
        lda #7
        sta s7_col
        lda #%11101010
        sta s7_mc
        lda bs
        cmp #5
        bne +
        lda clock
        and #4
        bne rn_
+       jsr place
        lda bs                  ; aiming or stuck: it shakes
        beq .calm2
        cmp #1
        beq .shake
        cmp #3
        bne .calm2
.shake  lda clock
        and #2
        beq .calm2
        inc py
.calm2  lda clock
        and #8
        ldy bs
        cpy #3                  ; it struggles
        bne +
        lda clock
        asl
        and #8
+       ldy od,x
        beq +
        ora #4
+       clc
        adc #F_NYMPH
        ldy bs
        cpy #6
        bne +
        lda #F_NDEAD
+       pha
        lda px
        pha
        lda pxh
        pha
        lda arm
        beq .noarm
        lda od+BIG_
        bne .al
        lda px                  ; the harpoon comes out from under the head
        clc
        adc #24
        bcc +
        inc pxh
        clc
+       adc arm
        sta px
        bcc .as
        inc pxh
        bcs .as
.al     lda px
        sec
        sbc arm
        sta px
        bcs .as
        dec pxh
.as     lda od+BIG_
        lsr
        clc
        adc #F_ARM
        ldx #7
        jsr spr
.noarm  pla
        sta pxh
        pla
        sta px
        pla
        ldx #2
-       pha
        jsr spr
        pla
        clc
        adc #1
        inx
        cpx #4
        bne +
        pha
        lda px
        clc
        adc #24
        sta px
        bcc ++
        inc pxh
++      pla
+       cpx #6
        bne -
.rn     rts

        !if * > $cf7e { !error "too long: the tank, second part" }
!warn "tank, second part ends at ", *
