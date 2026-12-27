; ---------------------------------------------------------------- the bedroom, group 7. Assembled by itself for OVL ($b000), like src/cellar.asm.
; lv_kind 11 the bedroom: do not wake them. 12 the bonus room: the river in the painting. Pictures tools/bed.py, sprites tools/bedspr.py, tune src/lull.asm
        !to "build/bed.bin", plain
        !source "build/bedmain.inc"
        !source "build/bed_frames.inc"
px      = $30
pxh     = $31
py      = $32
DIGCOL  = 36
        * = OVL
        jmp bload
        jmp bleave
        jmp binit
        jmp bframe
        jmp bdraw
        jmp bminit
        jmp bmusic

P_ROOM  = 0                     ; places in the list at PACKED
P_BONUS = 2
P_SPR   = 6
P_PART2 = 8

bload   lda #>YSPR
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
bleave  lda #0
        sta $d029
        sta $d02b
        sta s7_exp
        lda #>YSAVE
        ldx #>YSPR
        jmp copy9
bminit  jmp lull_init
bmusic  jmp lull

NDOORS  = 8
binit   lda #1
        sta door                ; a lost life unpacks the picture again
        sta mgone
        sta mgone+1
        ldx #b_end-b_vars-1
        lda #0
-       sta b_vars,x
        dex
        bpl -
        sta s7_exp
        lda nitems
        clc
        adc #3                  ; three bones in the wardrobe
        sta left
        ldx #NDOORS-1
-       lda d_first,x
        sta dt,x
        lda d_bone,x
        sta dbone,x
        dex
        bpl -
        lda #150
        sta tfr
        lda #110
        sta wt
        lda #30
        sta mcool
        lda #90
        sta mcool+1
        lda #1
        sta os+2                ; the dust bunny
        lda #110
        sta ox+2
        lda #163
        sta oy+2
        lda #2
        sta pgr
; what the program has to put into a new picture
fresh   lda #255
        sta mcells
        jsr meter
        jsr clockface
        ldx #NDOORS-1
-       jsr drawdoor
        dex
        bpl -
        ldx #BN-1
        lda #8+4
-       sta $d800+14*40+B0,x
        sta $d800+15*40+B0,x
        sta $d800+16*40+B0,x
        sta $d800+17*40+B0,x
        dex
        bpl -
        jmp duvet

b_vars
ouch    !byte 0
ox      !fill 3,0               ; two moths and the dust bunny
oxh     !fill 3,0
oy      !fill 3,0
od      !fill 3,0
os      !fill 3,0
ot      !fill 3,0
mcool   !byte 0,0
hush    !byte 0                 ; the music box stops
noise   !byte 0                 ; 255 = they wake up
mcells  !byte 0
pgr     !byte 0                 ; ground and speed in the frame before
pvy     !byte 0
creak   !byte 0                 ; the loose board he stands on
tfr     !byte 0                 ; the clock
tmin    !byte 0
alarm   !byte 0
wst     !byte 0                 ; the wave through the duvet: runs, waits, where
wt      !byte 0
wx      !byte 0
onbed   !byte 0
hv      !fill 11,0              ; height of the duvet at the edges of its columns
dst     !fill NDOORS,0          ; doors: 0 shut, 1 opens, 2 open, 3 about to shut
dt      !fill NDOORS,0
dbone   !fill NDOORS,0
trap    !byte 0                 ; shut in behind door 1-8
trt     !byte 0
push    !byte 0
pdir    !byte 0
cst     !byte 0                 ; awake: 1 the light goes on, 2 the hand comes, 3 and takes him away
cnt     !byte 0
hs      !byte 0
cx      !byte 0
cxh     !byte 0
cy      !byte 0
used    !byte 0                 ; been in the painting
lastbar !byte 0
csec    !byte 0                 ; the river
cfrm    !byte 0
nth     !byte 0
rid     !byte 0
bx      !fill 2,0
bd      !fill 2,0
b_end
        !if b_end-b_vars > 127 { !error "too many" }

bframe  lda #0
        sta ouch
        lda lv_kind
        cmp #12
        bne +
        jmp inriver
+       lda cst
        beq +
        jmp caught
+       lda trap
        beq +
        jsr trapped
        jmp .on
+       jsr listen
.on     jsr time
        jsr wave
        jsr doors
        jsr inside
        jsr moths
        jsr bunny
        jsr shove
        jsr snore
        lda ground
        sta pgr
        lda vyl
        sta pvy
        jsr meter
        lda noise
        cmp #255
        bne +
        jmp wake
+       lda used                ; into the painting?
        ora ground
        ora xh
        bne .r_bframe
        lda yl
        cmp #52
        bcs .r_bframe
        lda xl
        sec
        sbc #62
        cmp #54
        bcs .r_bframe
        jmp goriver
.r_bframe      rts

; ---------------------------------------------------------------- noise
louder  clc                     ; a more
        adc noise
        bcc +
        lda #255
+       sta noise
        rts
half    lda xh                  ; the middle of Amigo, in half pixels
        lsr
        lda xl
        ror
        clc
        adc #6
        rts
listen  lda pgr
        bne .stood
        lda ground
        beq .stood
        ldx pvy                 ; he has come down on something
        cmp #2
        bne .wood
        jsr half
        cmp #96                 ; the rug is soft
        bcc .hard
        cmp #133
        bcc .stood
.hard   lda #10
        cpx #3
        bcc +
        lda #10
        jsr startsfx
        lda #60
+       jsr louder
        jmp .stood
.wood   lda #6
        cpx #3
        bcc +
        lda #28
+       jsr louder
.stood  ldy #0                  ; the loose boards
        lda ground
        cmp #2
        bne .board
        jsr half
        cmp #83
        bcc .board
        iny
        cmp #93
        bcc .board
        dey
        cmp #135
        bcc .board
        cmp #145
        bcs .board
        ldy #2
.board  cpy creak
        sty creak
        beq +
        tya
        beq +
        lda #12
        jsr startsfx
        lda #44
        jsr louder
+       lda bark
        cmp #17
        bne +
        lda #110
        jsr louder
+       lda clock
        lsr
        bcs .r_listen
        lda noise
        beq .r_listen
        cmp #255
        beq .r_listen
        dec noise
.r_listen      rts

MCOL    = 26
meter   lda noise
        lsr
        lsr
        lsr
        lsr
        sta tmp
        asl
        adc tmp                 ; 0-45
        lsr
        lsr
        ldy noise
        cpy #255
        bne +
        lda #12
+       cmp mcells
        beq .r_meter
        sta mcells
        ldx #11
-       lda #8
        cpx mcells
        bcs +
        lda m_col,x
+       sta $d800+3*40+MCOL,x
        dex
        bpl -
        lda #0                  ; near the end the music box stops: everybody listens
        ldx mcells
        cpx #9
        bcc +
        lda #1
+       ora cst
        sta hush
.r_meter
        rts
m_col   !byte 13,13,13,13,13,15,15,15,15,10,10,10

; they snore in time with the music, on the second beat of every other bar
snore   lda z_bar
        cmp lastbar
        beq .r_snore
        lda u_e
        cmp #2
        bne .r_snore
        lda z_bar
        sta lastbar
        lsr
        bcs .r_snore
        lda hush
        ora sfx
        bne .r_snore
        lda #5
        jmp startsfx
.r_snore
        rts

; ---------------------------------------------------------------- the weather station: a minute is three seconds. At seven it rings
CLOCKC  = SCREEN+14*40
time    dec tfr
        bne .r2
        lda #150
        sta tfr
        inc tmin
        lda tmin
        cmp #60
        bcc +
        lda #40                 ; snooze
        sta tmin
        lda #255
        sta noise
        sta alarm
        bne clockface
+       cmp #50
        bcc clockface
        lda #8
        jsr startsfx
clockface
        lda #DIGIT0
        sta CLOCKC
        lda colon_c
        sta CLOCKC+2
        lda #DIGIT0+6
        ldx alarm
        beq +
        lda #DIGIT0+7
+       sta CLOCKC+1
        lda tmin
        ldy alarm
        beq +
        lda #0
+       ldy #DIGIT0
-       cmp #10
        bcc +
        sbc #10
        iny
        bne -
+       sty CLOCKC+3
        clc
        adc #DIGIT0
        sta CLOCKC+4
        lda #5
        ldx tmin
        cpx #50
        bcs +
        ldx alarm
        beq ++
+       lda #2
++      ldx #4
-       sta $d800+14*40,x
        dex
        bpl -
.r2     rts

; ---------------------------------------------------------------- somebody turns over: a wave runs through the duvet. Jump on its crest!
B0      = 10
BN      = 10
SUPER   = -1560
wave    lda gas                 ; a smell under the duvet: at once
        cmp #50
        bne +
        lda wst
        bne +
        lda #6
        sta wt
+       lda wst
        bne .runs
        lda clock
        and #3
        bne .stand
        dec wt
        beq .go
        lda wt
        cmp #5
        bne .stand
        lda #9                  ; a grunt first
        jsr startsfx
        jmp .stand
.go     inc wst
        lda #0
        sta wx
        beq .stand
.runs   lda wx
        clc
        adc #2
        sta wx
        cmp #130
        bcc +
        lda #0
        sta wst
        lda clock               ; the next one in seven to twelve seconds
        and #63
        adc #90
        sta wt
        jsr duvet
        jmp .stand
+       and #3
        bne .stand
        jsr duvet
.stand  jsr surf
        bcs .off
        sta sy
        lda vyl
        bmi .jumped
        lda onbed
        beq .inair
        lda ground              ; on the pillows
        bne .off
.snap   lda sy
        sec
        sbc #21
        sta yl
        lda #0
        sta yf
        sta vyf
        sta vyl
        lda #1
        sta ground
        sta onbed
        lda wst                 ; the crest takes him along
        beq .r3
        jsr crest
        cmp #18
        bcs .r3
        lda xl
        adc #2
        sta xl
.r3     rts
.inair  lda ground
        bne .off
        lda oldfeet
        sec
        sbc #5
        bcc +
        cmp sy
        bcs .off
+       lda yl
        clc
        adc #21
        cmp sy
        bcs .snap
.off    lda #0
        sta onbed
        rts
.jumped lda onbed
        beq .off3
        lda wst
        beq .off3
        jsr crest
        clc                     ; a little early is all right
        adc #9
        cmp #43
        bcs .off3
        lda #<SUPER
        sta vyf
        lda #>SUPER
        sta vyl
        lda #7
        jsr startsfx
.off3   lda #0
        sta onbed
        rts
crest   sec                     ; where he is, from 14 behind the crest: a = 14 - (middle - crest) + ...
        lda wx
        adc #56-12+13-1
        sec
        sbc xl                  ; crest - middle + 13, a big number when far away
        rts
sy      !byte 0

; the duvet under his middle: a = line, carry set = he is not over it
surf    lda xh
        bne .no
        lda xl
        sec
        sbc #B0*8-12
        bcc .no
        cmp #BN*8
        bcs .no2
        pha
        lsr
        lsr
        lsr
        tax
        lda hv,x
        asl
        asl
        asl
        sta tmp
        lda hv+1,x
        sec
        sbc hv,x
        sta tmp2
        pla
        and #7
        tay
        lda tmp
-       dey
        bmi +
        clc
        adc tmp2
        jmp -
+       lsr
        eor #$ff
        sec
        adc #144
        clc
        rts
.no     sec
.no2    rts

duvet   ldx #10
.h      lda duv_b,x
        sta hv,x
        lda wst
        beq .hn
        txa
        asl
        asl
        asl
        clc
        adc #24
        sec
        sbc wx
        bcs +
        eor #$ff
        adc #1
+       cmp #19
        bcs .hn
        tay
        lda w_bump,y
        clc
        adc hv,x
        cmp #9
        bcc +
        lda #8
+       sta hv,x
.hn     dex
        bpl .h
        ldx #0
.c      lda hv,x                ; shape = 7 * left + right - left + 3
        asl
        sta tmp
        asl
        adc tmp                 ; 6 * left
        clc
        adc hv+1,x
        adc #3
        tay
        lda duv0_c,y
        sta SCREEN+14*40+B0,x
        lda duv1_c,y
        sta SCREEN+15*40+B0,x
        lda duv2_c,y
        sta SCREEN+16*40+B0,x
        lda duv3_c,y
        sta SCREEN+17*40+B0,x
        inx
        cpx #BN
        bne .c
        rts

; ---------------------------------------------------------------- the wardrobe: eight doors go by themselves, 0-4 above, 5-7 below
SHU     = 9                     ; rows he stands on in there
SHL     = 13
d_col   !byte 20,24,28,32,36,24,28,32
d_first !byte 4,14,24,9,19,12,2,21
d_bone  !byte 0,1,0,0,1,0,1,0
d_time  !byte 20,1,28,4         ; times eight frames
d_tile  !byte 0,1,2,1
doors   lda clock
        and #7
        tax
        inx
        cpx trap                ; he is in there
        beq .dr
        dex
        dec dt,x
        bne .dr
        ldy dst,x
        iny
        tya
        and #3
        sta dst,x
        tay
        lda d_time,y
        sta dt,x
        tya
        beq .shuts
        jsr drawdoor
        lda dst,x
        cmp #2
        bne .dr
        jmp hatch
.shuts  jsr drawdoor
        jsr isin
        bcs .dr
        inx
        stx trap
        lda #60
        sta trt
        lda d_col-1,x           ; in the middle
        jsr mid
        lda #30
        jsr louder
        lda #10
        jmp startsfx
.dr     rts
mid     asl                     ; Amigo to column a + half a cell
        asl
        asl
        sta xl
        lda #0
        rol
        sta xh
        lda xl
        ora #4
        sta xl
        rts
; does he stand in door x? carry clear = yes
isin    lda ground
        cmp #1
        bne .not
        lda #SHU*8-21
        cpx #5
        bcc +
        lda #SHL*8-21
+       cmp yl
        bne .not
        lda d_col,x
        asl
        asl
        sta tmp
        jsr half
        sec
        sbc tmp
        cmp #16
        rts
.not    sec
        rts
trapped lda xl
        and #$f8
        ora #4
        sta xl
        ldx trap
        dex
        lda #SHU*8-21
        cpx #5
        bcc +
        lda #SHL*8-21
+       sta yl
        lda d_col,x
        jsr mid
        lda #0
        sta vyf
        sta vyl
        sta bark
        sta firet
        lda #1
        sta ground
        dec trt
        bne .dr
        lda #2                  ; the door gives way
        sta dst,x
        lda #12
        sta dt,x
        lda #0
        sta trap
        lda #8
        jsr startsfx
; door x as it is now
drawdoor
        stx dx0
        ldy dst,x
        lda d_tile,y
        cpx #5
        bcc +
        adc #2                  ; + 3
+       tay
        lda t_lo,y
        sta .ch+1
        clc
        adc t_n,y
        sta .co+1
        lda t_hi,y
        sta .ch+2
        adc #0
        sta .co+2
        lda t_n,y
        sta tmp
        ldy #4                  ; first row
        cpx #5
        bcc +
        ldy #9
+       sty tmp2
        lda d_col,x
        sta .col+1
        ldx #0
.row    ldy tmp2
        jsr rowptr
        inc tmp2
.col    ldy #0
-
.ch     lda $ff00,x
        sta (ptr),y
.co     lda $ff00,x
        sta (ptr3),y
        iny
        inx
        txa
        and #3
        bne -
        cpx tmp
        bne .row
        ldx dx0                 ; can he stand in it?
        ldy #SHU
        cpx #5
        bcc +
        ldy #SHL
+       sty tmp2
        lda rowlo,y
        sta ptr
        lda rowhi,y
        sta ptr+1
        lda dst,x
        lsr                     ; 2 and 3: yes
        ldy .col+1
        sta (ptr),y
        iny
        sta (ptr),y
        iny
        sta (ptr),y
        iny
        sta (ptr),y
        lda dst,x
        cmp #2
        bne .nobone
        lda dbone,x
        cmp #1
        bne .nobone
        ldy tmp2
        dey
        jsr rowptr
        ldy .col+1
        ldx #0
-       iny
        lda bone_c,x
        sta (ptr),y
        lda bone_k,x
        sta (ptr3),y
        inx
        cpx #3
        bne -
        ldx dx0
.nobone rts
dx0     !byte 0
rowptr  lda rowlo,y
        sta ptr
        sta ptr3
        lda rowhi,y
        clc
        adc #>(SCREEN-ATTR)
        sta ptr+1
        adc #$d8->SCREEN
        sta ptr3+1
        rts
t_lo    !byte <up0_c,<up1_c,<up2_c,<low0_c,<low1_c,<low2_c
t_hi    !byte >up0_c,>up1_c,>up2_c,>low0_c,>low1_c,>low2_c
t_n     !byte 20,20,20,56,56,56

; the bones in there
inside  ldx #NDOORS-1
.i      lda dbone,x
        cmp #1
        bne .in
        lda dst,x
        cmp #2
        bne .in
        lda d_col,x
        asl
        asl
        adc #10
        sta tmp
        jsr half
        sec
        sbc tmp
        bcs +
        eor #$ff
        adc #1
+       cmp #10
        bcs .in
        lda #SHU*8-4-10
        cpx #5
        bcc +
        lda #SHL*8-4-10
+       sec
        sbc yl
        bcs +
        eor #$ff
        adc #1
+       cmp #13
        bcs .in
        inc dbone,x
        jsr drawdoor
        inc SCREEN+27           ; two digits
        lda SCREEN+27
        cmp #DIGIT0+10
        bcc +
        lda #DIGIT0
        sta SCREEN+27
        inc SCREEN+26
+       ldy #3
        lda #1
        jsr score
        lda #3
        jsr startsfx
        jsr found
.in     dex
        bpl .i
        rts

; ---------------------------------------------------------------- sprites, after draw
bdraw   lda #0
        sta s7_exp
        sta pxh
        lda lv_kind
        cmp #12
        bne .droom
        lda #%01111110
        sta s7_mc
        lda #8
        sta $d029
        sta $d02a
        sta $d02b
        sta $d02c
        ldx #2
        ldy #0
-       lda bx,y
        sta px
        lda #BOATY+50-9
        sta py
        lda #F_BOAT
        jsr spr
        inx
        lda px
        clc
        adc #24
        sta px
        lda #0
        adc #0
        sta pxh
        lda #F_BOAT+1
        jsr spr
        lda #0
        sta pxh
        inx
        iny
        cpy #2
        bne -
        rts
.droom  lda #1
        sta s7_col
        lda #110                ; who sleeps there
        sta px
        lda #77+50
        sta py
        lda hush
        beq ++
        lda #80+50              ; they listen: a yellow sign, a red one when they are awake
        sta py
        lda #7
        ldx cst
        beq +
        lda #2
+       sta s7_col
        lda #F_AWAKE
        bne +
++
        lda clock
        lsr
        lsr
        lsr
        lsr
        lsr
        lda #F_ZZZ
        adc #0
+       ldx #7
        jsr spr
        lda trap
        beq +
        lda s_on
        and #%11111100
        sta s_on
+       lda cst
        cmp #2
        bcc .beasts
        lda #%01111110          ; the hand, twice as big
        sta s7_mc
        lda #%00111100
        sta s7_exp
        lda #0
        sta $d029
        sta $d02a
        sta $d02b
        sta $d02c
        lda cx
        sec
        sbc #12
        sta px
        lda cxh
        sbc #0
        sta pxh
        lda hs
        sta py
        ldx #2
        lda #F_HAND
-       jsr spr
        inx
        lda py
        sec
        sbc #42
        bcc .dr0
        sta py
        lda #F_ARM
        cpx #6
        bne -
.dr0    rts
.beasts lda #%01010010
        sta s7_mc
        lda #15
        sta $d029
        sta $d02a
        lda #12
        sta $d02b
        ldx #1
.dm     lda os,x
        beq .dn
        jsr place
        lda os,x
        cmp #2
        bne +
        lda #F_MOTHD
        bne ++
+       txa                     ; flutters
        asl
        asl
        sta tmp
        lda clock
        lsr
        lsr
        adc tmp
        and #7
        tay
        lda py
        clc
        adc flut,y
        sta py
        lda clock
        lsr
        lsr
        lda #F_MOTH
        adc #0
++      inx
        inx
        jsr spr
        dex
        dex
.dn     dex
        bpl .dm
        lda os+2
        beq .dr0
        ldx #2
        jsr place
        lda os+2
        cmp #2
        bne +
        lda #F_DPUFF
        bne ++
+       lda ox+2
        lsr
        lsr
        lsr
        lda #F_DUST
        adc #0
++      ldx #4
        jmp spr
flut    !byte 0,2,4,5,4,2,0,-1

        !zone z_ylib {
        !source "src/ylib.asm"
        }
        !source "build/bed_tiles.inc"
        !if * > $c000 { !error "too long: the bedroom" }
!warn "bedroom, first part ends at ", *

PART2   = $c900
        * = PART2
; ---------------------------------------------------------------- moths come out of the wardrobe, 0 and 1. os 0 in there, 1 flies after him, 2 dizzy, 3 flees
hatch   ldy #1
-       lda os,y
        ora mcool,y
        beq +
        dey
        bpl -
        rts
+       lda d_col,x
        clc
        adc #1
        asl
        asl
        asl
        sta ox,y
        lda #0
        rol
        sta oxh,y
        lda #SHU*8-26
        cpx #5
        bcc +
        lda #SHL*8-26
+       sta oy,y
        lda #1
        sta os,y
        lda #230
        sta ot,y
.hr     rts
moths   ldx #1
-       jsr moth
        dex
        bpl -
        rts
moth    lda os,x
        bne +
        lda clock
        and #3
        bne .hr
        lda mcool,x
        beq .hr
        dec mcool,x
        rts
+       cmp #3
        beq .flees
        cmp #2
        bne .flies
        lda oy,x                ; dizzy
        cmp #163
        bcs +
        adc #2
        sta oy,x
        rts
+       dec ot,x
        bne .hr
        lda #3
        sta os,x
        rts
.flees  lda oy,x
        sec
        sbc #2
        sta oy,x
        cmp #20
        bcs .hr
        lda #0
        sta os,x
        lda #75
        sta mcool,x
        rts
.flies  jsr ingas
        bcc +
        lda #2
        sta os,x
        lda #150
        sta ot,x
        lda #4
        jsr startsfx
        lda #1
        ldy #3
        jmp score
+       lda clock
        and #1
        bne +
        dec ot,x                ; tired of it
        beq .away
+       jsr dist
        lda bark
        cmp #17
        bne +
        lda tmp
        cmp #90
        bcs +
        lda tmp2
        cmp #60
        bcc .away
+       lda tmp
        cmp #13
        bcs .chase
        lda tmp2
        cmp #12
        bcs .chase
        lda trap
        ora safe
        bne .away
        lda #1                  ; in his face: he falls
        sta vyl
        lda #0
        sta vyf
        sta ground
        lda #12
        sta push
        jsr side
        sta pdir
        lda #8
        jsr startsfx
        lda #14
        jsr louder
.away   lda #3
        sta os,x
        rts
.chase  lda clock
        and #3
        beq .up
        jsr side
        beq .right
        lda ox,x
        bne +
        dec oxh,x
+       dec ox,x
        jmp .up
.right  inc ox,x
        bne .up
        inc oxh,x
.up     lda clock
        and #1
        beq .mr
        lda oy,x
        cmp yl
        beq .mr
        bcs +
        inc oy,x
        rts
+       dec oy,x
.mr     rts
; which way is Amigo from object x? 0 = to the right, 2 = to the left
side    lda ox,x
        cmp xl
        lda oxh,x
        sbc xh
        lda #0
        bcc +
        lda #2
+       cmp #0
        rts

; pushed aside
shove   lda push
        beq .nx
        dec push
        lda pdir
        bne .sleft
        lda xl
        clc
        adc #2
        sta xl
        bcc +
        inc xh
+       lda xh
        beq .nx
        lda xl
        cmp #<296
        bcc .nx
        lda #<296
        sta xl
.nx     rts
.sleft  lda xl
        sec
        sbc #2
        sta xl
        bcs .nx
        dec xh
        bpl .nx
        lda #0
        sta xl
        sta xh
        rts

; ---------------------------------------------------------------- the dust bunny under the bed: it makes him sneeze. os 0 gone, 1 rolls, 2 a puff of dust
bunny   ldx #2
        lda os+2
        beq .gone
        cmp #2
        beq .puff
        jsr ingas
        bcc +
        lda #1
        ldy #3
        jsr score
        jmp .blow
+       jsr dist
        lda bark
        cmp #17
        bne +
        lda tmp
        cmp #60
        bcs +
        lda tmp2
        cmp #20
        bcc .blow
+       lda tmp
        cmp #15
        bcs .rolls
        lda tmp2
        cmp #13
        bcs .rolls
        jsr side
        sta pdir
        lda #14
        sta push
        lda #90                 ; atchoo
        jsr louder
        lda #7
        jsr startsfx
.blow   lda #2
        sta os+2
        lda #18
        sta ot+2
        rts
.puff   dec ot+2
        bne .ny2
        lda #0
        sta os+2
        lda #200
        sta ot+2
        rts
.gone   lda clock
        and #1
        bne .ny2
        dec ot+2
        bne .ny2
        lda xh                  ; not in his face
        bne +
        lda xl
        cmp #150
        bcs +
        lda yl
        cmp #140
        bcc +
        inc ot+2
        rts
+       lda #1
        sta os+2
        lda #62
        sta ox+2
        lda #0
        sta od+2
        rts
.rolls  lda clock
        and #3
        beq .ny2
        lda od+2
        bne +
        inc ox+2
        lda ox+2
        cmp #126
        bcc .ny2
        lda #2
        sta od+2
        rts
+       dec ox+2
        lda ox+2
        cmp #62
        bcs .ny2
        lda #0
        sta od+2
.ny2    rts

; ---------------------------------------------------------------- awake! The light goes on, and somebody carries him out
wake    lda #1
        sta cst
        lda #0
        sta trap
        sta onbed
        sta push
        sta gas
        lda #45
        sta cnt
        lda xl
        sta cx
        lda xh
        sta cxh
        lda yl
        sta cy
        ldx #5
        jsr light
        jsr meter
        lda #4
        ldx alarm
        beq +
        lda #9
+       jmp startsfx
light   ldy #5                  ; six colours of the room and the floor, from l_set + x
-       lda l_set,x
        sta lv_bg,y
        dex
        dey
        bpl -
        rts
l_set   !byte 10,0,1, 8,0,7
        !byte 6,0,14, 9,0,8
caught  lda cst
        cmp #2
        beq .down
        bcs .lift
        lda alarm               ; beep beep
        beq +
        lda cnt
        and #7
        bne +
        lda #3
        jsr startsfx
+       dec cnt
        bne .hold
        inc cst
        lda #14
        sta hs
        bne .hold
.down   lda hs
        clc
        adc #5
        sta hs
        sbc #26                 ; the neck
        bcc .hold
        cmp cy
        bcc .hold
        inc cst
        lda #2
        jsr startsfx
        jmp .hold
.lift   lda hs
        sec
        sbc #4
        sta hs
        cmp #38
        bcc .out
        sbc #26
        sta cy
.hold   lda cx
        sta xl
        lda cxh
        sta xh
        lda cy
        sta yl
        lda #0
        sta vyf
        sta vyl
        sta bark
        sta firet
        sta gas
        sta idle+1
        lda #1
        sta ground
        rts
.out    lda lv_sx
        sta xl
        lda lv_sy
        sta yl
        lda #0
        sta xh
        sta vyf
        sta vyl
        sta cst
        sta noise
        sta alarm
        sta hush
        sta safe
        lda #2
        sta ground
        sta pgr
        ldx #1
-       lda #0
        sta os,x
        lda #60
        sta mcool,x
        dex
        bpl -
        ldx #11
        jsr light
        jsr clockface
        jsr meter
        jmp hurt2               ; may start the level again: nothing after this

; ---------------------------------------------------------------- the river in the painting: eight long seconds. Two boats, two leaves, do not fall in
BOATY   = 148                   ; the line he stands on
RSEC    = 62                    ; frames of a second there
goriver lda #1
        sta used
        ldx #13
        lda #0
-       sta th,x
        dex
        bpl -
        sta nth
        sta gas
        sta rid
        sta push
        sta vyf
        sta vyl
        sta xh
        sta hush
        sta onbed
        sta bd
        ldy #P_BONUS
        jsr room
        lda #10
        sta xl
        lda #17*8-21
        sta yl
        lda #66
        sta bx
        lda #222
        sta bx+1
        lda #2
        sta bd+1
        lda #8
        sta csec
        lda #RSEC
        sta cfrm
        lda #7
        jsr startsfx
        jmp digit
inriver jsr things
        lda nth
        cmp th_n
        bne +
.outp   jmp .leave
+       dec cfrm
        bne .boats
        lda #RSEC
        sta cfrm
        dec csec
        beq .outp
        jsr digit
        lda #8
        jsr startsfx
.boats  ldx #1
.bo     lda bd,x
        bne .bl
        inc bx,x
        lda bx,x
        cmp b_hi,x
        bcc .bn
        lda #2
        bne .bt
.bl     dec bx,x
        lda bx,x
        cmp b_lo,x
        bcs .bn
        lda #0
.bt     sta bd,x
.bn     dex
        bpl .bo
        lda vyl
        bmi .notin
        lda xh
        bne .water
        ldx #1
.ri     lda xl                  ; over boat x?
        clc
        adc #12-4
        sec
        sbc bx,x
        cmp #41
        bcs .rn
        inx
        cpx rid                 ; he was on it
        beq .rides
        dex
        lda ground
        bne .rn
        lda oldfeet
        cmp #BOATY+4
        bcs .rn
        lda yl
        cmp #BOATY-21
        bcc .rn
        inx
        stx rid
.rides  dex
        lda #BOATY-21
        sta yl
        lda bd,x                ; it takes him along
        bne +
        inc xl
        bne ++
+       dec xl
++      lda #0
        sta yf
        sta vyf
        sta vyl
        lda #1
        sta ground
        rts
.rn     dex
        bpl .ri
.notin  lda #0
        sta rid
.water  lda yl
        cmp #140
        bcc +
        lda ground
        beq .leave
+       rts
.leave  lda #0                  ; out of the painting again, down on the bed
        sta wst
        sta th_n
        sta gas
        sta rid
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
        sta pgr
        sta pvy
        sta vyf
        sta vyl
        sta ground
        sta xh
        lda #100
        sta wt
        lda #96
        sta xl
        lda #50
        sta yl
        lda #60
        sta safe
        jsr fresh
        lda #7
        jmp startsfx
b_lo    !byte 64,166
b_hi    !byte 134,222

        !zone z_lull {
        !source "src/lull.asm"
        }
        !source "build/lull.inc"
        !if * > $d000 { !error "too long: the bedroom, second part" }
!warn "bedroom, second part ends at ", *
