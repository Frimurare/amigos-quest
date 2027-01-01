; Amigo - platform game for the Commodore 64 (PAL). Assemble with ACME, see build.sh
        !to "build/amigo.prg", cbm
        !source "build/frames.inc"
        !source "build/yard_frames.inc"

NLEVELS = 29
LV      = $3700                 ; level file: parameters, colour RAM, attributes, charset, screen (tools/level.py)
lv_bg   = LV                    ; $d021-$d023 of the room, then of the floor
lv_sx   = LV+6
lv_sy   = LV+7
m_x     = LV+8                  ; mice: start, and how far they run
m_xh    = LV+10
m_y     = LV+12
m_min   = LV+14
m_minh  = LV+16
m_max   = LV+18
m_maxh  = LV+20
nitems  = LV+22
i_x     = LV+24                 ; things: middle in half pixels, kind 0 bone 1 meatball, screen address
i_y     = LV+30
i_kind  = LV+36
i_lo    = LV+42
i_hi    = LV+48
i_wall  = LV+54                 ; three chars and three colours of wall behind each
i_wcol  = LV+72
lv_split = LV+90                ; raster line where the second set of colours starts
lv_water = LV+91                ; Amigo swims from this height and down, 0 = no water
lv_foe  = LV+93                 ; per enemy: first sprite frame, colour, hits it takes, speed, 15 = bobs
lv_foec = LV+95
lv_hp   = LV+97
lv_spd  = LV+99
lv_bob  = LV+101
lv_ex   = LV+103                ; the way out: middle in half pixels, line; 0 = none
lv_ey   = LV+104
lv_kind = LV+105                ; 1 = the kitchen sink: tap, plug and a big rat, 2 = the garden in snow, 3 = the conservatory, 4 and more = src/yard.asm
lv_mux  = LV+119                ; raster line between two sets of enemies, 0 = one set; others see guests.asm
lv_slot = LV+120                ; first sprite of each enemy and guest: 2, 4 upper, 8, 10 lower half
lv_ring = LV+92                 ; first of five moving chars: bubbles 2 + 2, surface; 0 = none
COLSRC  = $3800
ATTR    = $3c00
CHARS   = $4000
SCREEN  = $4800                 ; vic bank 1
SPRPTR  = $4bf8
DIGIT0  = 27                    ; char number of "0"
HEART   = 43
MICE    = 2
LIVES   = 5

; --- zero page ---
tick    = $02
joy     = $03                   ; 1 = pressed: up down left right fire
joyold  = $04
ptr     = $05                   ; 2
tmp     = $07
tmp2    = $08
xf      = $09                   ; Amigo x, 8.8 + high byte
xl      = $0a
xh      = $0b
yf      = $0c                   ; Amigo y of the top line, picture coordinates
yl      = $0d
vyf     = $0e
vyl     = $0f
ground  = $10                   ; 0 = in the air, 1 = platform, 2 = floor
dir     = $11                   ; 0 right, 2 left
anim    = $12
bark    = $13                   ; frames left of the bark
idle    = $14                   ; 2
safe    = $16                   ; cannot be hurt
hearts  = $17
frame   = $18
oldfeet = $19
sfx     = $1a                   ; 0 = quiet
sfxt    = $1b
won     = $1c
clock   = $1d
left    = $1e                   ; things left to find
mx      = $20                   ; mouse x low (MICE)
mxh     = $22
my      = $24
mdir    = $26
mstate  = $28                   ; 0 runs, 1-255 stunned frames left
mgone   = $2a                   ; 0 here, 1 gone, 2-255 knocked out, frames left
gas     = $44                   ; frames left of the fart cloud
gasx    = $45                   ; 2
gasy    = $47
nogas   = $48                   ; frames until the next one is ready
farted  = $49                   ; let go of fire first
pose    = $4a
firet   = $4b
dropt   = $4c
level   = $4d

        * = $0801
        !byte $0c,$08,$0a,$00,$9e,$32,$30,$36,$34,$00,$00,$00
        * = $0810
        lda #$36                ; no BASIC
        sta $01
        lda #0
        sta $d020
        sta $d021
        sta $d011               ; dark while loading
        jsr title
restart ldx #255
        txs
        lda #0
        sta open
        sta door
        lda #1
        sta level
        sta group
        ldx #$31                ; after the ending the name is that of the last group
        stx n_lev+1
        jsr showload
        lda #<n_spr             ; packed
        jsr load
        ldx #3
-       lda spr_at,x
        sta u_src,x
        dex
        bpl -
        jsr unpack
        lda #<n_lev
        jsr load
        jsr loadlevel
        sei
        lda #$7f
        sta $dc0d
        lda $dc0d
        lda #$20                ; screen $4800, charset $4000
        sta $d018
        lda #1
        sta $d025               ; white
        lda #10
        sta $d026               ; pink
        lda #%01101010
        sta $d01c
        lda #0
        sta $d017
        sta $d01d
        sta $d01b
        ldx #6
-       lda sprcol,x
        sta $d027,x
        dex
        bpl -
        lda #7                  ; yellow stars
        sta $d02e
        ldx #$18
        lda #0
-       sta $d400,x
        dex
        bpl -
        lda #15
        sta $d418
        jsr newgame
        jsr showlevel

; ---------------------------------------------------------------- main loop, once per frame
main    lda tick
-       cmp tick
        beq -
        inc clock
        ldy #3                  ; in a bonus room? the ending tells how many he has found
-       lda lv_kind
        cmp b_kind,y
        bne +
        sta bfound,y
+       dey
        bpl -
        jsr bubbles
        jsr home
        lda won
        beq +
        jsr winner
        jsr ovdraw
        jmp main
+       jsr readjoy
        jsr sink
        jsr amigo
        jsr ovframe
        jsr mice
        jsr guests
        jsr items
        jsr exit
        bcc +
        jsr nextlevel
        jmp main
+       jsr draw
        jsr snow
        jsr ovdraw
        jmp main

; code that is loaded with its levels, at OVL
OVL     = $b000
ovinit  ldy #6
        bne .ov
ovframe ldy #9
        bne .ov
ovdraw  ldy #12
.ov     lda lv_kind
        cmp #4
        bcc +
        sty .ovj+1
.ovj    jmp OVL
+       rts
ovlon   !byte 0

; the chars that move: two rings of 16 bytes roll up, the surface rolls sideways
bubbles lda lv_kind             ; 16 and on: the shrimp tank
        beq .bub
        cmp #16
        bcc .bdone
.bub    lda lv_ring
        beq .bdone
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
        bcs .bdone
        ldy #0
        jsr .roll
        lda clock
        and #2
        bne +
        ldy #16
        jsr .roll
+       lda clock
        and #6
        bne .bdone
        ldy #39
-       lda (ptr),y
        ldx #0
        stx tmp
        lsr
        ror tmp
        lsr
        ror tmp
        ora tmp
        sta (ptr),y
        dey
        cpy #32
        bcs -
.bdone  rts
.roll   lda (ptr),y
        pha
        ldx #15
-       iny
        lda (ptr),y
        dey
        sta (ptr),y
        iny
        dex
        bne -
        pla
        sta (ptr),y
        rts

; load the file whose two letters are at a (all names on one page)
load    sta ptr
        lda #>n_spr
        sta ptr+1
        ldy #0
        lda (ptr),y
        sta fl_name
        iny
        lda (ptr),y
        sta fl_name+1
        jsr fl_load             ; the 1541 fast loader from Crank It
        bcs +
        rts
+       lda #1                  ; another drive: the slow way
        ldx $ba
        ldy #1
        jsr $ffba
        lda #2
        ldx #<fl_name
        ldy #>fl_name
        jsr $ffbd
        lda #0
        jsr $ffd5
        bcs loaderr
        sei
        rts
loaderr lda #$1b                ; red border = file missing
        sta $d011
        lda #2
        sta $d020
        jmp *
n_spr   !pet "sp"
n_lev   !pet "g1"
n_title !pet "ti"
n_end   !pet "en"
n_over  !pet "go"
group   !byte 0
spr_at  !byte 0,$90,0,$4c           ; from, to

; everything dark and quiet, then the next level file
loadlevel
        sei
        lda #0
        sta $d01a
        sta $d011
        sta $d015
        sta $d404
        sta $d40b
        sta $d412
        sta sfx
        ldx #19
-       sta taken,x
        dex
        bpl -
        ldx #19                 ; keep hearts, score and bones
-       lda SCREEN+8,x
        sta hud,x
        dex
        bpl -
        ldx level               ; the levels of one place are loaded together
        lda l_grp-1,x
        cmp group
        beq +
        sta group
        pha
        lda ovlon
        beq ++
        jsr OVL+3               ; puts the sprites back
        lda #0
        sta ovlon
++      pla
        pha
        jsr showload
        pla
        clc
        adc #$30                ; g1 - g9, then ga, gb ...
        cmp #$3a
        bcc .gname
        adc #6
.gname  sta n_lev+1
        lda #<n_lev
        jsr load
        sei
        ldx group
        ldy l_code-1,x
        beq +
        inc ovlon
        lda #>OVL
        jsr blob
        jsr OVL
+       lda #0
        sta $d011
        sta $d020
        sta $d021
        lda #$20
        sta $d018
        ldx level
        ldy l_idx-1,x
        lda #>LV
blob    sta u_dst+1             ; unpack number y / 2 of the group to page a
        lda #0
        sta u_dst
        lda PACKED,y
        sta u_src
        lda PACKED+1,y
        sta u_src+1
        jmp unpack
PACKED  = $7e00

; picture, sprites and interrupts on
showlevel
        lda #2                  ; vic bank 1
        sta $dd00
        jsr music_init
        lda #251
        sta $d012
        lda #<irq_bottom
        sta $0314
        lda #>irq_bottom
        sta $0315
        lda #$1b
        sta $d011
        lda #1
        sta $d01a
        sta $d019
        cli
        rts

; fire when everything is found
nextlevel
        inc level
        lda level
        cmp #NLEVELS+1
        bcc +
        ldx #<n_end             ; that was the last one: the ending
        lda #18
        jmp present
+       jsr loadlevel
        ldx #19
-       lda hud,x
        sta SCREEN+8,x
        dex
        bpl -
        jsr startlevel
        jmp showlevel
hud     !fill 20,0

sprcol  !byte 0,15,0,12,0,12,13

; no hearts left: one life less and the level again, or the whole game
die     ldx #T_COW              ; the cheat of the title: they never run out
        lda cheat
        bne +
        dec lives
        beq gameover
        lda lives
        clc
        adc #DIGIT0
        sta b_text+T_LIVES+1
        ldx #T_LIVES
        cmp #DIGIT0+1
        bne +
        ldx #T_LIFE
+       ldy #0
        lda #75
        jsr big
        jsr bigoff
        lda door                ; the garage door is open: unpack the room again
        beq +
        jsr loadlevel
        lda #0
        sta door
        jsr +
        jmp showlevel
+       ldx #5                  ; points and bones as when the level began
-       lda atstart,x
        sta SCREEN+14,x
        dex
        bpl -
        lda atstart+6
        sta SCREEN+26
        lda atstart+7
        sta SCREEN+27
        lda atstart+8
        sta SCREEN+25
        jmp newlife
gameover
        ldx #11
-       lda t_over,x
        sta SCREEN,x
        lda #1
        sta $d800,x
        dex
        bpl -
        lda #4
        jsr startsfx
        ldx #T_OVER             ; big letters, then the churchyard, title/ending.asm
        ldy #16
        lda #110
        jsr big
        jsr bigoff
        ldx #<n_over
        lda #20
; a picture of its own ($8000), then back to the title. The sprites and the code of the levels are loaded again after that
present stx .pn+1
        jsr showload
        lda #0
        sta sfx
        sta ovlon
        sta $d404
        sta $d40b
        sta $d412
.pn     lda #0
        jsr load
        jsr $8000
        lda #19
        jsr showload
        jsr title
        jmp restart

; eight letters across the picture, in sprites of double size. a = frames to wait, x = where in b_text, y = gap in the middle. The frames of the last
; eight sprites are kept in the old screen meanwhile
BIGP    = $7c00
BIGSAVE = $0400
big     sta btime
        stx btx
        sty bgap
        lda #0
        sta s_on
        sta l_on
        jsr oneframe
        jsr oneframe
        ldx #0
-       lda BIGP,x
        sta BIGSAVE,x
        lda BIGP+$100,x
        sta BIGSAVE+$100,x
        lda #0
        sta BIGP,x
        sta BIGP+$100,x
        inx
        bne -
        stx u_dst
        lda #>BIGP
        sta u_dst+1
        stx bn
.blet   ldx btx
        inc btx
        lda #0
        sta u_src+1
        lda b_text,x
        ldx #3
-       asl
        rol u_src+1
        dex
        bne -
        sta u_src
        lda u_src+1
        adc #>CHARS
        sta u_src+1
        ldy #0
.brow   sty by
        lda (u_src),y
        pha
        lsr
        lsr
        lsr
        lsr
        tax
        lda wide,x              ; a pixel here is every second bit there
        sta bl
        asl
        ora bl
        sta bl
        pla
        and #15
        tax
        lda wide,x
        sta br
        asl
        ora br
        sta br
        tya                     ; two rows of three bytes each
        asl
        adc by
        asl
        tay
        jsr .btwo
        iny
        jsr .btwo
        ldy by
        iny
        cpy #8
        bne .brow
        lda u_dst
        clc
        adc #64
        sta u_dst
        bcc +
        inc u_dst+1
+       inc bn
        lda bn
        cmp #8
        bne .blet
        ldx #7                  ; where they stand
-       lda $d027,x
        sta bcol,x
        lda #7
        sta $d027,x
        txa
        clc
        adc #(BIGP-$4000)/64
        sta s_ptr,x
        lda #100
        sta s_y,x
        dex
        bpl -
        ldx #5                  ; the picture goes dark
-       lda lv_bg,x
        sta bbg,x
        lda #0
        sta lv_bg,x
        dex
        bpl -
        ldx #0
        txa
-       sta $d828,x
        sta $d900,x
        sta $da00,x
        sta $db00,x
        inx
        bne -
        lda s7_col
        sta bs7
        lda s7_mc
        sta bs7+1
        lda s7_exp
        sta bs7+2
        lda #7
        sta s7_col
        sta scol+2
        sta scol+4
        sta scol+8
        sta scol+10
        lda #0
        sta s7_mc
        sta s_msb
        lda #255
        sta s7_exp
        lda bgap
        lsr
        eor #255
        sec
        adc #56
        ldx #0
        stx bhi
.bpos   sta s_x,x
        pha
        lda bhi                 ; the ninth bit; sprite 0 ends up lowest
        lsr
        ror s_msb
        pla
        clc
        adc #32
        bcc +
        inc bhi
+       cpx #3
        bne +
        clc
        adc bgap
        bcc +
        inc bhi
+       inx
        cpx #8
        bne .bpos
        lda s_msb
        and #%00111100
        sta l_msb
        ldx #3                  ; sprites 2-5 are set again in the middle of some pictures
-       lda s_x+2,x
        sta s_x+8,x
        lda s_y+2,x
        sta s_y+8,x
        lda s_ptr+2,x
        sta s_ptr+8,x
        dex
        bpl -
        lda #%00111100
        sta l_on
        lda #255
        sta s_on
        ldx btime
-       jsr oneframe
        dex
        bne -
        rts
.btwo   lda bl
        sta (u_dst),y
        iny
        lda br
        sta (u_dst),y
        iny
        rts
bigoff  lda #0
        sta s_on
        sta l_on
        jsr oneframe
        jsr oneframe
        ldx #0
-       lda BIGSAVE,x
        sta BIGP,x
        lda BIGSAVE+$100,x
        sta BIGP+$100,x
        inx
        bne -
        ldx #7
-       lda bcol,x
        sta $d027,x
        dex
        bpl -
        ldx #5
-       lda bbg,x
        sta lv_bg,x
        dex
        bpl -
        lda bs7
        sta s7_col
        lda bs7+1
        sta s7_mc
        lda bs7+2
        sta s7_exp
        rts
btime   !byte 0
btx     !byte 0
bgap    !byte 0
bn      !byte 0
bhi     !byte 0
by      !byte 0
bl      !byte 0
br      !byte 0
bcol    !fill 8,0
bs7     !fill 3,0
bbg     !fill 6,0
b_text
T_OVER  = *-b_text
        !byte 7,1,13,5,15,22,5,18
T_LIVES = *-b_text
        !byte 0,0,0,12,9,22,5,19
T_LIFE  = *-b_text
        !byte 0,DIGIT0+1,0,12,9,6,5,0
T_COW   = *-b_text
XCHAR   = DIGIT0+11             ; the x in front of the bones
bone1   inc SCREEN+27           ; one bone more: two digits, from 100 on the first one takes the place of the x
        lda SCREEN+27
        cmp #DIGIT0+10
        bcc +
        lda #DIGIT0
        sta SCREEN+27
        inc SCREEN+26
        lda SCREEN+26
        cmp #DIGIT0+10
        bcc +
        lda #DIGIT0
        sta SCREEN+26
        lda #DIGIT0+1
        sta SCREEN+25
+       rts
t_cow   !byte 0,3,15,23,1,18,4,0
cheat   !byte 0                 ; CANDY on the title
oneframe
        lda tick
-       cmp tick
        beq -
        rts
t_over  !byte 7,1,13,5,0,15,22,5,18,0,0,0      ; GAME OVER
lives   !byte 0
b_kind  !byte 7,10,12,14        ; the chimney, the drum, the river, the moon
bfound  !fill 4,0               ; not 0 = has been there
atstart !fill 9,0

newgame lda #LIVES
        sta lives
        lda #0
        ldx #3
-       sta bfound,x
        dex
        bpl -
        lda #DIGIT0
        ldx #5
-       sta SCREEN+14,x
        dex
        bpl -
        sta SCREEN+26
        sta SCREEN+27
        lda #XCHAR
        sta SCREEN+25
newlife lda #3
        sta hearts
        lda #HEART
        sta SCREEN+8
        sta SCREEN+9
        sta SCREEN+10
startlevel
        lda lives
        clc
        adc #DIGIT0
        sta SCREEN+6
        lda cheat               ; COWARD instead of AMIGOx3
        beq +
        ldx #6
-       lda t_cow+1,x
        sta SCREEN,x
        dex
        bpl -
+       ldx #5
-       lda SCREEN+14,x
        sta atstart,x
        dex
        bpl -
        lda SCREEN+26
        sta atstart+6
        lda SCREEN+27
        sta atstart+7
        lda SCREEN+25
        sta atstart+8
        ldx #0
        stx won
        stx bedtime
        stx sfx
        jsr colours
        lda open                ; shut the way out again
        beq +
        jsr swapexit
+       jsr sinkinit
        jsr restore             ; put things back after a lost game
        lda nitems
        clc
        adc #MICE
        sta left
        ldx #MICE-1
-       lda m_x,x
        sta mx,x
        lda m_xh,x
        sta mxh,x
        lda m_y,x
        sta my,x
        lda lv_hp,x
        sta hp,x
        lda lv_spd,x
        sta mspd,x
        lda #0
        sta mhurt,x
        sta macc,x
        sta mdir,x
        sta mstate,x
        sta mgone,x
        dex
        bpl -
        lda lv_sx
        sta xl
        lda lv_sy
        sta yl
        lda #0
        ldx #dropt-gas
-       sta gas,x
        dex
        bpl -
        sta swim
        sta spin
        lda lv_foec
        sta $d02a
        lda lv_foec+1
        sta $d02c
        lda #0
        sta xh
        sta xf
        sta yf
        sta vyf
        sta vyl
        sta dir
        sta anim
        sta bark
        sta idle
        sta idle+1
        lda #$1f                ; keys held from before do not count
        sta joy
        lda #2
        sta ground
        lda #100
        sta safe
        jsr guestinit
        jsr snowinit
        jmp ovinit
colours ldx #0
-       lda COLSRC,x
        sta $d800,x
        lda COLSRC+$100,x
        sta $d900,x
        lda COLSRC+$200,x
        sta $da00,x
        lda COLSRC+$300,x
        sta $db00,x
        inx
        bne -
        rts

; ---------------------------------------------------------------- joystick, port 2
readjoy lda joy
        sta joyold
        lda $dc00
        eor #$1f
        and #$1f
        sta joy
        rts

; ---------------------------------------------------------------- Amigo
SPEED   = 416                   ; 1.6 pixels a frame
SWIMSP  = 256
LEAPV   = -1000                 ; out of the water
SINK    = 14
STROKE  = 420
GRAV    = 56
JUMPV   = -1240                 ; 52 pixels high

amigo   ldx #<SPEED
        ldy #>SPEED
        lda swim
        beq +
        ldx #<SWIMSP
        ldy #>SWIMSP
+       stx speed
        sty speed+1
        lda safe
        beq +
        dec safe
+       lda joy
        beq .still
        lda #0
        sta idle
        sta idle+1
        beq .notidle
.still  inc idle
        bne .notidle
        inc idle+1
        bne .notidle
        lda #$80                ; keep sleeping
        sta idle+1
.notidle
        ; bark
        lda bark
        beq +
        dec bark
+       lda joyold
        eor #$ff
        and joy
        sta tmp                 ; newly pressed
        lda nogas
        beq +
        dec nogas
+       lda joy                 ; fire + down = fart
        and #$12
        cmp #$12
        bne .nofart
        lda #0
        sta firet
        sta bark
        lda farted
        ora nogas
        bne .nobark
        jsr fart
        jmp .nobark
.nofart lda joy
        and #$10
        bne +
        sta farted
+       lda tmp
        and #$10
        beq +
        lda lv_water            ; no barking on the water levels
        beq .land
        lda swim
        beq .nobark
        jsr stroke
        jmp .nobark
.land   lda #5                  ; wait a moment, maybe down follows
        sta firet
+       lda firet
        beq .nobark
        dec firet
        bne .nobark
        lda bark
        bne .nobark
        lda #18
        sta bark
        lda #1
        jsr startsfx
.nobark ; left and right
        ldx #2
-       lda xf,x
        sta oldx,x
        dex
        bpl -
        lda joy
        and #8
        beq .noright
        lda #0
        sta dir
        clc
        lda xf
        adc speed
        sta xf
        lda xl
        adc speed+1
        sta xl
        bcc +
        inc xh
+       lda xh
        beq .walk
        lda xl
        cmp #<296
        bcc .walk
        lda #<296
        sta xl
        bne .walk
.noright
        lda joy
        and #4
        beq .nowalk
        lda #2
        sta dir
        sec
        lda xf
        sbc speed
        sta xf
        lda xl
        sbc speed+1
        sta xl
        bcs .walk
        dec xh
        bpl .walk
        lda #0
        sta xl
        sta xh
        sta xf
.walk   inc anim
        jmp .jump
.nowalk lda #0
        sta anim

.jump   lda swim
        ora lv_kind             ; the empty sink has walls too
        beq +
        jsr solid
        bcc +
        ldx #2
-       lda oldx,x
        sta xf,x
        dex
        bpl -
+       lda lv_water
        beq .todry
        lda yl
        cmp lv_water
        bcs .swim
        lda swim
        beq .todry
        lda #0
        sta swim
        lda spin                ; a push at the surface = a leap
        beq .todry
        lda #<LEAPV
        sta vyf
        lda #>LEAPV
        sta vyl
        lda #2
        jsr startsfx
        jmp .air
.todry  jmp .dry
.swim   lda swim
        bne +
        inc swim
        lda #7                  ; splash
        jsr startsfx
+       lda #0
        sta ground
        sta idle
        sta idle+1
        lda spin
        beq +
        dec spin
+       clc                     ; sinks when the legs are still
        lda vyf
        adc #SINK
        sta vyf
        bcc +
        inc vyl
+       lda vyl
        bmi +
        cmp #1
        bcc +
        lda #1
        sta vyl
        lda #0
        sta vyf
+       lda yl
        sta oldfeet
        clc
        lda yf
        adc vyf
        sta yf
        lda yl
        adc vyl
        sta yl
        jsr solid
        bcc +
        lda oldfeet
        sta yl
        lda #0
        sta yf
        sta vyf
        sta vyl
+       lda yl
        cmp #163                ; the bottom
        bcc +
        lda #163
        sta yl
        lda #0
        sta yf
        sta vyf
        sta vyl
+       rts
stroke  lda #22                 ; the legs spin like a propeller, every push lifts him
        sta spin
        sec
        lda vyf
        sbc #<STROKE
        sta vyf
        lda vyl
        sbc #>STROKE
        sta vyl
        bpl +
        cmp #$fe                ; not faster than 2 pixels a frame
        bcs +
        lda #$fe
        sta vyl
        lda #0
        sta vyf
+       lda #15
        jmp startsfx
spin    !byte 0
speed   !word 0
oldx    !fill 3,0
swim    !byte 0

.dry    lda ground
        beq .air
        lda tmp
        and #1
        beq .nojump
        lda #<JUMPV
        sta vyf
        lda #>JUMPV
        sta vyl
        lda #0
        sta ground
        lda #2
        jsr startsfx
        jmp .air
.nojump lda joy                 ; down (without fire) = drop through a platform
        and #$12
        cmp #2
        beq +
        lda #0
        sta dropt
        beq .support
+       lda ground
        cmp #1
        bne .support
        inc dropt
        lda dropt
        cmp #5
        bcc .support
        inc yl
        lda #0
        sta dropt
        sta ground
        sta vyf
        lda #1
        sta vyl
        jmp .air
.support
        lda yl
        clc
        adc #21
        jsr under
        sta ground
        beq .fallen
        rts
.fallen lda #0
        sta vyf
        sta vyl
        rts

.air    lda vyl                 ; let go of up = shorter jump
        bpl .grav
        lda lv_water
        bne .grav
        lda joy
        and #1
        bne .grav
        lda vyl
        cmp #$fe
        bcs .grav
        lda #$fe
        sta vyl
.grav   clc
        lda vyf
        adc #<GRAV
        sta vyf
        lda vyl
        adc #>GRAV
        sta vyl
        bmi .move
        cmp #6
        bcc .move
        lda #5
        sta vyl
.move   lda yl
        clc
        adc #21
        sta oldfeet
        clc
        lda yf
        adc vyf
        sta yf
        lda yl
        adc vyl
        sta yl
        cmp #18                 ; ceiling
        bcs +
        lda #18
        sta yl
+       lda vyl
        bmi .up
        lda yl
        clc
        adc #21
        tay
        and #$f8                ; top line of the cell the feet are in
        sta tmp2
        cmp oldfeet
        bcc .done               ; the feet were already below it
        tya
        jsr under
        beq .done
        sta ground
        lda tmp2
        sec
        sbc #21
        sta yl
        lda #0
        sta yf
        sta vyf
        sta vyl
.done   rts
.up     lda lv_kind             ; the roof of the snow tunnel
        cmp #2
        bne .done
        jsr solid
        bcc .done
        lda oldfeet
        sec
        sbc #21
        sta yl
        lda #0
        sta yf
        sta vyf
        sta vyl
        rts

; a cloud where Amigo's tail is, for one second
fart    inc farted
        lda #50
        sta gas
        lda #100
        sta nogas
        lda #20
        sta pose
        lda yl
        sta gasy
        lda dir
        bne .tailr
        sec
        lda xl
        sbc #16
        sta gasx
        lda xh
        sbc #0
        sta gasx+1
        bpl .fsnd
        lda #0
        sta gasx
        sta gasx+1
        beq .fsnd
.tailr  clc
        lda xl
        adc #16
        sta gasx
        lda xh
        adc #0
        sta gasx+1
.fsnd   lda #14
        ldx swim
        beq +
        lda #13                 ; bubbles
+       jmp startsfx

; what is under the feet?  a = feet line -> a = 0 nothing, 1 platform, 2 floor
under   lsr
        lsr
        lsr
        tay
        lda rowlo,y
        sta ptr
        lda rowhi,y
        sta ptr+1
        lda #6
        jsr .col
        sta tmp
        lda #17
        jsr .col
        cmp tmp
        bcs +
        lda tmp
+       cmp #0
        rts
.col    clc
        adc xl
        sta frame
        lda xh
        adc #0
        lsr
        lda frame
        ror
        lsr
        lsr
        tay
        lda (ptr),y
        and #3                  ; bit 7 = part of the garage door
        rts

; ---------------------------------------------------------------- mice
bob     !byte 0,1,2,4,6,8,9,10,10,9,8,6,4,2,1,0
mice    ldx #MICE-1
.m      lda mgone,x
        beq +
        jmp .next
+       lda mstate,x
        beq .runs
        dec mstate,x
        jmp .touch
.runs   lda lv_foe,x            ; the crab has had enough: it comes after him
        cmp #F_CRAB1
        bne +
        lda hp,x
        cmp #ANGRY+1
        bcs +
        jsr chase
        jmp .touch
+       lda lv_water            ; fish swim up and down a little
        beq +
        txa
        asl
        asl
        asl
        asl
        asl
        adc clock
        lsr
        lsr
        lsr
        and lv_bob,x
        tay
        lda m_y,x
        clc
        adc bob,y
        sta my,x
+       lda macc,x
        clc
        adc mspd,x
        sta macc,x
        bcc .touch
        lda mdir,x
        bne .mleft
        inc mx,x
        bne +
        inc mxh,x
+       lda mx,x
        cmp m_max,x
        lda mxh,x
        sbc m_maxh,x
        bcc .touch
        lda #2
        sta mdir,x
        bne .touch
.mleft  lda mx,x
        bne +
        dec mxh,x
+       dec mx,x
        lda m_min,x
        cmp mx,x
        lda m_minh,x
        sbc mxh,x
        bcc .touch
        lda #0
        sta mdir,x
.touch  lda gas                 ; in the cloud?
        beq .fresh
        sec
        lda mx,x
        sbc gasx
        sta tmp
        lda mxh,x
        sbc gasx+1
        tay
        lda tmp
        clc
        adc #19                 ; -19..19 -> 0..38
        sta tmp
        tya
        adc #0
        bne .fresh
        lda tmp
        cmp #39
        bcs .fresh
        lda my,x
        sec
        sbc gasy
        clc
        adc #15
        cmp #31
        bcs .fresh
        lda mhurt,x
        bne .fresh
        lda hp,x                ; the big rat does not mind
        beq .fresh
        dec hp,x
        beq .out
        lda #60                 ; a tough one: angry, faster, turns around
        sta mhurt,x
        lda mspd,x
        clc
        adc #42
        bcc +
        lda #255
+       sta mspd,x
        lda mdir,x
        eor #2
        sta mdir,x
        lda #4
        jsr startsfx
        ldy #3
        lda #1
        jsr score
        jmp .next
.out    lda #45                 ; knocked out, 300 points
        sta mgone,x
        lda #3
        ldy #3
        jsr score
        jsr found
        jmp .next
.fresh  sec                     ; distance to Amigo
        lda mx,x
        sbc xl
        sta tmp
        lda mxh,x
        sbc xh
        beq .pos
        cmp #$ff
        beq +
        jmp .next
+       lda tmp
        beq .far
        eor #$ff
        clc
        adc #1
        sta tmp
.pos    lda my,x
        sec
        sbc yl
        bcs +
        eor #$ff
        adc #1
+       sta tmp2
        lda bark                ; a fresh bark scares mice that are close
        cmp #17
        bne .nob
        lda tmp
        cmp #72
        bcs .nob
        lda tmp2
        cmp #20
        bcs .nob
        lda hp,x
        beq .nob
        lda #200
        sta mstate,x
.nob    lda tmp
        cmp #16
        bcs .far
        lda tmp2
        cmp #14
        bcs .far
        lda mstate,x
        beq .bites
        lda #1                  ; caught
        sta mgone,x
        lda #3
        jsr startsfx
        ldy #3
        lda #5                  ; 500 points, once per mouse
        jsr score
        jsr found
        jmp .next
.bites  lda safe
        bne .next
        jsr hurt
.far
.next   dex
        bmi +
        jmp .m
+       rts
hurt    lda #4                  ; a heart less; the last one: back to the main loop with a new game
        jsr startsfx
        lda #100
        sta safe
        ldy hearts
        lda #0
        sta SCREEN+7,y
        dec hearts
        bne +
        pla
        pla
        jmp die
+       rts

; ---------------------------------------------------------------- bones and meatballs
items   ldx nitems
        dex
.i      lda taken,x
        beq +
.nojmp  jmp .no
+
        lda xh                  ; item x and Amigo x in half pixels
        lsr
        lda xl
        ror
        clc
        adc #6
        sec
        sbc i_x,x
        bcs +
        eor #$ff
        adc #1
+       cmp #11
        bcs .nojmp
        lda yl
        clc
        adc #10
        sec
        sbc i_y,x
        bcs +
        eor #$ff
        adc #1
+       cmp #13
        bcs .nojmp
        lda i_kind,x
        cmp #3                  ; the plug sits tight until the sink is full
        bne +
        lda phase
        cmp #2
        bne .nojmp
+       inc taken,x
        jsr erase
        lda i_kind,x
        beq .bone
        cmp #2
        bcc .ball
        beq +
        lda #3                  ; plug out: phase 3
        bne ++
+       lda #1                  ; tap: phase 1
++      sta phase
        ldy #3
        lda #2
        jsr score
        jmp .snd
.ball
        jsr heal
        ldy #3
        lda #2
        jsr score
        jmp .snd
.bone   jsr bone1
        ldy #3
        lda #1
        jsr score
.snd    lda #3
        jsr startsfx
        jsr found
.no     dex
        bmi +
        jmp .i
+       rts

heal    lda hearts              ; meatball: a new heart, or points when full
        cmp #3
        bcs +
        inc hearts
        tay
        lda #HEART
        sta SCREEN+8,y
+       rts

erase   jsr i_ptr               ; remember the three cells, then the wall behind them
        lda ptr
        sta ptr3
        lda ptr+1
        clc
        adc #$d8->SCREEN
        sta ptr3+1
        stx tmp
        lda k_lo,x              ; = 3 * x
        tax
        ldy #0
-       lda (ptr),y
        sta (ptr2),y
        lda i_wall,x
        sta (ptr),y
        lda i_wcol,x
        sta (ptr3),y
        inx
        iny
        cpy #3
        bne -
        ldx tmp
        rts
ptr3    = $32
ptr2    = $30
i_ptr   lda i_lo,x
        sta ptr
        lda i_hi,x
        sta ptr+1
        lda k_lo,x
        sta ptr2
        lda #>keep
        sta ptr2+1
        rts
restore ldx nitems
        dex
-       lda taken,x
        beq ++
        jsr i_ptr
        ldy #2
.r      lda (ptr2),y
        sta (ptr),y
        dey
        bpl .r
        lda #0
        sta taken,x
++      dex
        bpl -
        rts

; add a to score digit y (0 = first of six)
score   clc
        adc SCREEN+14,y
        cmp #DIGIT0+10
        bcc +
        sbc #10
        sta SCREEN+14,y
        lda #1
        dey
        bpl score
        rts
+       sta SCREEN+14,y
        rts

exit    lda open                ; swims into the open pipe? -> carry set
        beq .noex
        lda xh
        lsr
        lda xl
        ror
        clc
        adc #6
        sec
        sbc lv_ex
        bcs +
        eor #$ff
        adc #1
+       cmp #11
        bcs .noex
        lda yl
        clc
        adc #10
        sec
        sbc lv_ey
        bcs +
        eor #$ff
        adc #1
+       cmp #20
        bcs .noex
        dec open
        sec
        rts
.noex   clc
        rts
swapexit                        ; the four chars of the grating and of the open pipe change places
        txa                     ; keeps x
        pha
        lda open
        eor #1
        sta open
        lda lv_ring
        clc
        adc #5
        sta ptr
        lda #0
        ldx #3
-       asl ptr
        rol
        dex
        bne -
        adc #>CHARS
        sta ptr+1
        ldy #31
-       lda (ptr),y
        pha
        tya
        ora #32
        tay
        lda (ptr),y
        sta tmp
        pla
        sta (ptr),y
        tya
        and #31
        tay
        lda tmp
        sta (ptr),y
        dey
        bpl -
        pla
        tax
        rts
open    !byte 0
hp      !fill MICE,0
mspd    !fill MICE,0
macc    !fill MICE,0
mhurt   !fill MICE,0

; is Amigo's body in a wall (attribute 3)? -> carry set
solid   ldx #2
.sy     lda yl
        clc
        adc s_dy,x
        lsr
        lsr
        lsr
        tay
        lda rowlo,y
        sta ptr
        lda rowhi,y
        sta ptr+1
        ldy #2
.sx     sty tmp2
        lda xl
        clc
        adc s_dx,y
        sta frame
        lda xh
        adc #0
        lsr
        lda frame
        ror
        lsr
        lsr
        tay
        lda (ptr),y
        cmp #3
        beq .hit
        ldy tmp2
        dey
        bpl .sx
        dex
        bpl .sy
        clc
        rts
.hit    sec
        rts
s_dx    !byte 4,12,19
s_dy    !byte 4,11,19

found   dec left
        bne +
        lda lv_kind             ; the sink opens when the water is gone
        cmp #1
        beq +
        cmp #3                  ; home: Amigo wants to go to bed
        bne ++
        inc bedtime
        lda #3
        jmp startsfx
++      lda lv_ex
        beq .allof
        jsr swapexit
        lda #3
        jmp startsfx
.allof
        lda #0
        sta safe
        lda #1
        sta won
+       rts

; everything found: Amigo barks, fire starts again
winner  jsr readjoy
        lda bedtime             ; sleeps
        bne +
        lda clock
        and #63
        bne +
        lda #18
        sta bark
        lda #1
        jsr startsfx
+       lda bark
        beq +
        dec bark
+       lda ground
        ora swim
        bne +
        lda #0
        sta joy
        jsr amigo
        jmp draw
+       lda joyold
        eor #$ff
        and joy
        and #$10
        beq +
        jmp nextlevel
+       jmp draw

; ---------------------------------------------------------------- shadow registers
draw    lda pose
        beq +
        dec pose
+       lda #F_STAND
        sta frame
        lda ground
        ora swim
        bne +
        lda #F_JUMP
        bne .set
+       lda pose
        beq +
        lda #F_FART
        bne .set
+       lda bark
        beq +
        lda #F_BARK
        bne .set
+       lda swim
        beq +
        lda clock
        ldx spin
        bne .fast
        lsr                     ; slow paddling
        lsr
        lsr
.fast   lsr
        and #3
        asl
        asl
        adc #F_SWIM1
        bne .set
+       lda anim
        beq .rest
        lsr
        lsr
        and #3
        asl
        asl
        adc #F_RUN1
        bne .set
.rest   lda idle+1              ; asleep after ten seconds
        cmp #2
        bcc .set2
        lda clock
        and #63
        cmp #32
        lda #F_SLEEP1
        bcc .set
        lda clock
        and #127
        cmp #32
        bne +
!ifndef NOSNORE {
        lda #5
        jsr startsfx            ; snore
}
+       lda #F_SLEEP2
.set    sta frame
.set2   lda frame
        clc
        adc dir
        sta s_ptr
        adc #1
        sta s_ptr+1
        lda #%11
        sta tmp                 ; sprites on
        lda safe
        and #4
        beq +
        lda #0
        sta tmp
+       lda #0
        sta n_on
        sta n_msb
        sta tmp2                ; x bit 8
        lda xl
        clc
        adc #24
        sta s_x
        sta s_x+1
        lda xh
        adc #0
        beq +
        lda #%11
        sta tmp2
+       lda yl
        clc
        adc #50
        sta s_y
        sta s_y+1
        ldx #MICE-1
.dm     lda mgone,x
        beq .dhere
        cmp #1
        beq .dn2
        dec mgone,x
        lda lv_water            ; a dead fish floats up
        beq .dhere
        dec my,x
.dhere  lda mhurt,x             ; blinks when hit
        beq +
        dec mhurt,x
        and #4
        bne .dn2
+       jsr onbit
        lda clock
        lsr
        lsr
        lsr
        ldy mstate,x
        beq +
        lda #0                  ; stunned: stands still and shakes
+       and #1
        asl
        asl
        adc lv_foe,x
        ldy mgone,x
        beq +
        lda lv_foe,x            ; third frame = knocked out
        clc
        adc #8
+       clc
        adc mdir,x
        ldy lv_slot,x
        sta s_ptr,y
        adc #1
        sta s_ptr+1,y
        lda mstate,x
        lsr
        and #1
        adc #0
        adc mx,x
        sta frame
        lda mxh,x
        adc #0
        sta oldfeet
        lda frame
        clc
        adc #24
        sta s_x,y
        sta s_x+1,y
        lda oldfeet
        adc #0
        beq +
        jsr msbbit
+       lda my,x
        clc
        adc #50
        sta s_y,y
        sta s_y+1,y
.dn2    dex
        bmi +
        jmp .dm
+       jsr drawguests
        lda gas                 ; the cloud
        beq .nogas
        dec gas
        lda lv_water            ; under water it rises
        beq +
        cmp gasy
        bcs +
        lda clock
        and #1
        bne +
        dec gasy
+       lda tmp
        ora #$40
        sta tmp
        lda gas
        ldy #F_CLOUD+1
        cmp #44
        bcs +
        cmp #12
        bcc +
        and #8                  ; it bubbles
        beq ++
        ldy #F_CLOUD+3
        bne ++
+       ldy #F_PUFF+1
++      sty s_ptr+6
        lda gasy
        clc
        adc #50
        sta s_y+6
        lda gasx
        clc
        adc #24
        sta s_x+6
        lda gasx+1
        adc #0
        beq .nogas
        lda tmp2
        ora #$40
        sta tmp2
.nogas  lda tmp
        sta s_on
        lda tmp2
        sta s_msb
        lda n_on
        sta l_on
        lda n_msb
        sta l_msb
        rts
onbit   ldy lv_slot,x           ; the sprites of enemy x: upper or lower half of the picture
        lda m_bit,y
        cpy #8
        bcs +
        ora tmp
        sta tmp
        rts
+       ora n_on
        sta n_on
        rts
msbbit  ldy lv_slot,x
        lda m_bit,y
        cpy #8
        bcs +
        ora tmp2
        sta tmp2
        rts
+       ora n_msb
        sta n_msb
        rts

        !source "src/sfx.asm"

        !source "src/tunes.asm"

; ---------------------------------------------------------------- raster interrupts
irq_bottom                      ; line 251: score line colours, sprites
        lda #$c8
        sta $d016
        lda #0
        sta $d021
        lda lv_mux
        beq +
        lda scol+2
        sta $d02a
        lda scol+4
        sta $d02c
+       lda s7_col
        sta $d02e
        lda s7_mc
        sta $d01c
        lda s7_exp
        sta $d017
        sta $d01d
        ldx #7
-       txa
        asl
        tay
        lda s_x,x
        sta $d000,y
        lda s_y,x
        sta $d001,y
        lda s_ptr,x
        sta SPRPTR,x
        dex
        bpl -
        lda s_msb
        sta $d010
        sta f_msb               ; draw makes new ones before the picture is done
        lda s_on
        sta $d015
        sta f_on
        inc tick
        jsr sound               ; here, so that a busy frame never delays the music
        jsr music
        lda #64
        ldx #<irq_room
        ldy #>irq_room
        jmp setirq
irq_room                        ; the last score line is all yellow, change there
        ldx lv_bg
        ldy lv_bg+2
        lda #65
-       cmp $d012
        bcs -
        lda #$d8
        sta $d016
        stx $d021
        sty $d023
        lda lv_bg+1
        sta $d022
        lda lv_mux
        beq tofloor
        cmp lv_split            ; in the hot tub the colours change first
        bcs tofloor
tomux   ldx #<irq_mux
        ldy #>irq_mux
        jmp setirq
tofloor lda lv_split
        ldx #<irq_floor
        ldy #>irq_floor
        jmp setirq
irq_mux ldx #3                  ; halfway down sprites 2-5 become two other animals
-       txa
        asl
        tay
        lda s_x+8,x
        sta $d004,y
        lda s_y+8,x
        sta $d005,y
        lda s_ptr+8,x
        sta SPRPTR+2,x
        dex
        bpl -
        lda f_msb
        and #%11000011
        ora l_msb
        sta $d010
        lda f_on
        and #%11000011
        ora l_on
        sta $d015
        lda scol+8
        sta $d02a
        lda scol+10
        sta $d02c
        lda lv_mux
        cmp lv_split
        bcc tofloor
        bcs tobot
irq_floor                       ; black line above the checkered floor
        ldx lv_bg+3
        ldy lv_bg+5
        lda lv_split
-       cmp $d012
        bcs -
        lda lv_split            ; change in the border, after the line has been drawn
        and #7
        cmp #2                  ; a bad line: the loop has already waited that long
        beq +
        pha
        pla
        pha
        pla
        pha
        pla
        pha
        pla
        nop
        nop
+       lda lv_bg+4
        stx $d021
        sty $d023
        sta $d022
        lda lv_mux
        cmp lv_split
        bcc tobot
        jmp tomux
tobot   lda #251
        ldx #<irq_bottom
        ldy #>irq_bottom
setirq  sta $d012
        stx $0314
        sty $0315
        lda #1
        sta $d019
        jmp $ea81

s_x     !fill 12,0              ; 8-11 = sprites 2-5 in the lower half
s_y     !fill 12,0
s_ptr   !fill 12,F_STAND
scol    !fill 12,0
s7_col  !byte 7                 ; sprite 7: stars, sparks or a diamond
s7_mc   !byte %01101010
s7_exp  !byte 0
s_on    !byte 0
s_msb   !byte 0
f_on    !byte 0
f_msb   !byte 0
l_on    !byte 0
l_msb   !byte 0
n_on    !byte 0
n_msb   !byte 0

; ---------------------------------------------------------------- tables
m_bit   !byte 0,0,%001100,0,%110000,0,0,0,%001100,0,%110000        ; by first sprite, see lv_slot
k_lo    !for i,0,5 { !byte <(keep+i*3) }
taken   !fill 6,0
th      !fill 14,0              ; apples and diamonds, src/yard.asm
rowlo   !for i,0,24 { !byte <(ATTR+i*40) }
rowhi   !for i,0,24 { !byte >(ATTR+i*40) }
        !align 255,0
keep    !fill 18,0
        !source "src/fastload.asm"
        !zone z_guests {
        !source "src/guests.asm"
        }
        !zone z_screens {
        !source "src/screens.asm"
        }
        !if >n_spr != >(n_over+1) { !error "names on two pages" }
mainend
        !if * > LV { !error "too long" }
        * = $4c00               ; between the level and the sprites: loaded with the sprites, see build.sh
        !zone z_snow {
        !source "src/snow.asm"
        }
        !zone z_home {
        !source "src/home.asm"
        }
        !zone z_sink {
        !source "src/sink.asm"
        }
        !if * > $5000 { !error "too long: $4c00" }
extraend
        * = OVL                 ; the backyard, packed with its levels
        !zone z_yard {
        !source "src/yard.asm"
        }
yardend
        !if * > $c000 { !error "too long: the backyard" }
