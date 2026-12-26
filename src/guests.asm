; ---------------------------------------------------------------- the uninvited: they sting and bite, a fart stuns them, nothing kills them
; 1 = a wasp that comes in through the kitchen window, 2 = a fox, if somebody opens the garage door, 3 = bacteria in the pipes,
; 4 = red fish that swim slowly after Amigo; these can be killed, 5 = the cat, second guest in the kitchen: runs past, jump over it,
; 6 = a spider that drops on its thread and climbs up again
g_kind  = LV+118
g_x     = LV+124                ; as for the mice: start, and how far they go
g_xh    = LV+126
g_y     = LV+128
g_min   = LV+130
g_minh  = LV+132
g_max   = LV+134
g_maxh  = LV+136
g_bob   = LV+138
d_even  = LV+140                ; what is outside the door, for each row: char in even and odd columns, colour
d_odd   = LV+158
d_col   = LV+176
l_chr   = LV+194                ; the lever when it is pulled, 2 x 2 chars
l_adr   = LV+198
l_x     = LV+200
l_y     = LV+201
b_chr   = LV+202                ; the meatball in the snow
b_adr   = LV+204
b_x     = LV+206
b_y     = LV+207
c_open  = LV+208                ; the open cupboard in the kitchen, 6 rows of 5 chars
CATWAIT = 1500                  ; frames between two visits
DROWS   = 18
DROW0   = 5
STUN    = 170
ANGRY   = 4                     ; the crab: when so many hits are left
WASPLOW = 118                   ; its sprites are used again below

gx      !fill 2,0
gxh     !fill 2,0
gy      !fill 2,0
gdir    !fill 2,0
gon     !fill 2,0
gstun   !fill 2,0
gslide  !fill 2,0               ; frames it swims round a rock
gdead   !fill 2,0               ; frames it still floats, belly up
gpaid   !fill 2,0               ; points only the first times
gacc    !fill 2,0
gbase   !byte 0
gwait   !byte 0
gsoft   !byte 0                 ; does not sting yet
door    !byte 0                 ; 0 shut, 1 on its way up, 2 open
drow    !byte 0
bonus   !byte 0
detour  !byte 0
catw    !byte 0,0
gem     !byte 0                 ; the fox's diamond: 1 in its mouth, 2 on the floor, 3 taken
gemx    !byte 0,0
gemy    !byte 0
gemdir  !byte 0
gemt    !byte 0                 ; frames it still bounces
GEMLINE = 176

guestinit
        lda #0
        sta door
        sta gwait
        sta gsoft
        sta bonus
        sta detour
        sta gem
        lda #<450
        sta catw
        lda #>450
        sta catw+1
        ldx #1
-       ldy lv_slot,x           ; colours for the two halves
        lda lv_foec,x
        sta scol,y
        jsr kindof
        lda k_col,y
        ldy lv_slot+2,x
        beq +
        sta scol,y
+       lda g_x,x
        sta gx,x
        lda g_xh,x
        sta gxh,x
        lda g_y,x
        sta gy,x
        lda #0
        sta gdir,x
        sta gstun,x
        sta gdead,x
        sta gslide,x
        sta gacc,x
        ldy g_kind
        cpy #3
        bcc +
        lda #1
+       ldy lv_slot+2,x         ; nobody there
        bne +
        lda #0
+       sta gon,x
        lda #3
        sta gpaid,x
        dex
        bpl -
        lda gy
        sta gbase
        rts
; y = what guest x is
kindof  ldy g_kind
        cpy #1
        bne +
        cpx #1
        bne +
        ldy #5
+       rts
;             -  wasp fox bacteria fish cat spider
k_col   !byte 0, 7, 8, 5, 2, 15, 2
k_frm   !byte 0, F_WASP1, F_FOX1, F_BACT1, F_FISH1, F_CAT1, F_SPIDER
k_anim  !byte 0, 2, 8, 16, 8, 4, 0 ; bit of the clock that moves them
k_spd   !byte 0, 200, 100, 90, 120   ; pixels a frame / 256, the fox one more

guests  ldy g_kind
        bne +
        rts
+       lda gsoft
        beq +
        dec gsoft
+       cpy #1
        bne .nowasp
        jsr cat
        jsr cupb
        lda gon
        bne .all
        inc gwait               ; it takes a while to find the window
        lda gwait
        cmp #150
        bcc .all
        inc gon
        lda #50
        sta gsoft
        lda #9
        jsr startsfx
        jmp .all
.nowasp cpy #2
        bne .all
        jsr garage
.all    ldx #1
.g      lda gon,x
        bne +
        jmp .next
+       lda gdead,x             ; a dead fish floats up
        beq +
        dec gy,x
        dec gdead,x
        bne ++
        dec gon,x
++      jmp .next
+       jsr kindof
        cpy #5                  ; the cat does not mind farts
        bne +
        jmp .far
+       lda gstun,x
        beq +
        dec gstun,x             ; dizzy: stands still, harmless
        jmp .next
+       ldy g_kind
        cpy #6
        bne ++
        lda clock               ; the spider: legs, then down fast and up slowly
        lsr
        lsr
        and #2
        sta gdir,x
        lda gslide,x
        bne .climb
        inc gy,x
        lda gy,x
        cmp g_max,x
        bcc .sp
        inc gslide,x
        bne .sp
.climb  lda clock
        lsr
        bcs .sp
        dec gy,x
        lda gy,x
        cmp g_min,x
        bne .sp
        dec gslide,x
.sp     jmp .hit
++      cpy #2
        bne +
        jsr step                ; the fox runs, and turns when he has passed Amigo
        jsr facing
        ldy #2
+       lda gacc,x
        clc
        adc k_spd,y
        sta gacc,x
        bcc +
        cpy #4
        bne ++
        jsr seek
        jmp +
++      jsr step
+       ldy g_kind
        dey
        beq .wasp
        dey
        beq .hit
        dey
        bne .hit
        lda clock               ; bacteria float up and down
        lsr
        lsr
        lsr
        and g_bob,x
        tay
        lda g_y,x
        clc
        adc bob,y
        sta gy,x
        bne .hit
.wasp   lda clock
        and #63
        bne +
        jsr facing
+       lda clock               ; drifts to the height where Amigo is
        and #3
        bne .bobs
        lda gbase
        cmp yl
        beq .bobs
        bcs +
        cmp #WASPLOW
        bcs .bobs
        inc gbase
        bne .bobs
+       cmp #26
        bcc .bobs
        dec gbase
.bobs   lda clock
        lsr
        lsr
        and #15
        tay
        lda gbase
        clc
        adc bob,y
        sta gy,x

.hit    jsr .dist
        lda gas                 ; in the cloud?
        bne .y0_207
        jmp .bite
.y0_207
        sec
        lda gx,x
        sbc gasx
        sta tmp
        lda gxh,x
        sbc gasx+1
        tay
        lda tmp
        clc
        adc #19
        sta tmp
        tya
        adc #0
        bne .far
        lda tmp
        cmp #39
        bcs .far
        lda gy,x
        sec
        sbc gasy
        clc
        adc #15
        cmp #31
        bcs .far
.caught lda g_kind
        cmp #4
        bne +
        lda #40                 ; 300 points, not needed to get on
        sta gdead,x
        lda #3
        tay
        jsr score
        lda #4
        jsr startsfx
        jmp .next
+       lda #STUN
        sta gstun,x
        lda gem                 ; the fox drops his diamond
        cmp #1
        bne +
        inc gem
        lda #44
        sta gemt
        lda gx                  ; it flies away from Amigo
        cmp xl
        lda gxh
        sbc xh
        lda #0
        rol
        eor #1
        sta gemdir
+
        lda #4
        jsr startsfx
        lda gpaid,x
        beq .next
        dec gpaid,x
        lda #5                  ; 50 points
        ldy #4
        jsr score
        jmp .next
.far    jsr .dist
.bite   lda safe
        ora gsoft
        bne .next
        lda tmp                 ; close to Amigo?
        cmp #15
        bcs .next
        lda tmp2
        cmp #13
        bcs .next
        ; the last heart does not come back here
        jsr hurt
        jsr kindof
        cpy #5
        bne +
        lda #25                 ; a paw on the head
        sta gslide,x
        lda #11
        jmp startsfx
+       rts
.next   dex
        bmi +
        jmp .g
+       rts

; the cat: across the floor and out, back from there half a minute later
cat     lda gon+1
        beq .cwait
        lda gslide+1            ; busy with Amigo
        beq +
        dec gslide+1
        rts
+       lda gdir+1
        bne .cleft
        lda gx+1
        clc
        adc #2
        sta gx+1
        bcc +
        inc gxh+1
+       lda gxh+1
        cmp #1
        bne .cr
        lda gx+1
        cmp #<320
        bne .cr
        beq .cgone
.cleft  lda gx+1
        sec
        sbc #2
        sta gx+1
        bcs .cr
        dec gxh+1
        rts
.cgone  dec gon+1
        lda gdir+1
        eor #2
        sta gdir+1
        lda #<CATWAIT
        sta catw
        lda #>CATWAIT
        sta catw+1
.cr     lda gxh+1               ; out to the left?
        bpl +
        lda gdir+1
        beq +
        lda gx+1
        cmp #<-24
        beq .cgone
+       rts
.cwait  lda catw
        bne +
        dec catw+1
+       dec catw
        lda catw
        ora catw+1
        bne +
        inc gon+1
        lda #11                 ; you hear it coming
        jmp startsfx
+       rts

; the cupboard above the left end of the shelf: jump into it and it opens, jump again for the pink diamond
CUPX    = 136
cupb    lda gem
        cmp #3
        beq +
        lda gemt
        beq .cready
        dec gemt
+       rts
.cready lda #CUPX/2+5
        sta tmp
        lda #42
        sta tmp2
        lda xh
        jsr near
        bcs .cr2
        lda gem
        bne .ctake
        lda #2
        sta gem
        inc door                ; the room is unpacked again if the level is
        lda #40
        sta gemt
        lda #CUPX
        sta gemx
        lda #0
        sta gemx+1
        lda #35
        sta gemy
        jsr cupdraw
        lda #2
        jmp startsfx
.ctake  inc gem
        lda #5                  ; 500 points
        ldy #3
        jsr score
        lda #3
        jmp startsfx
.cr2    rts
cupdraw ldx #0
        lda #<(SCREEN+2*40+15)
        sta ptr
        lda #>(SCREEN+2*40+15)
        sta ptr+1
--      ldy #0
-       lda c_open,x
        sta (ptr),y
        inx
        iny
        cpy #5
        bne -
        lda ptr
        clc
        adc #40
        sta ptr
        bcc +
        inc ptr+1
+       cpx #30
        bne --
        rts

; how far from Amigo: tmp = across, tmp2 = up and down
.dist   sec
        lda gx,x
        sbc xl
        sta tmp
        lda gxh,x
        sbc xh
        beq +
        cmp #$ff
        bne .big
        lda #0
        sec
        sbc tmp
        bcs .big                ; just 0: exactly 256 away
        sta tmp
+       lda gy,x
        sec
        sbc yl
        bcs +
        eor #$ff
        adc #1
+       sta tmp2
        rts
.big    lda #255
        sta tmp
        sta tmp2
        rts

; turn to Amigo when he is more than 70 pixels behind
facing    sec
        lda gx,x
        sbc xl
        tay
        lda gxh,x
        sbc xh
        bmi .left
        bne +
        cpy #70
        bcc .stay
+       lda #2
        sta gdir,x
.stay   rts
.left   cmp #$ff
        bne +
        cpy #<-70
        bcs .stay
+       lda #0
        sta gdir,x
        rts

; one pixel closer to Amigo, but not through walls and not out of its half of the picture (g_min, g_max = lines)
seek    lda gx,x
        cmp xl
        lda gxh,x
        sbc xh
        lda #0
        bcc +
        lda gx,x
        eor xl
        beq .updown
        lda #2
+       sta gdir,x
        jsr .side
        jsr .wall
        bcc .updown
        lda gdir,x              ; back again
        eor #2
        jsr .side
        lda #34
        sta gslide,x
.updown lda gy,x
        sta .old
        ldy gslide,x
        beq +
        dec gslide,x
        ldy lv_slot+2,x         ; the upper fish over the rock, the lower one under it
        cpy #8
        jmp ++
+       cmp yl
        beq .r3
        bcc .down
        bcs .rise
++      bcc .rise
.down   lda gy,x
        cmp g_max,x
        bcs .r3
        inc gy,x
        bne ++
.rise   lda gy,x
        cmp g_min,x
        beq .r3
        bcc .r3
        dec gy,x
++      jsr .wall
        bcc .r3
        lda .old
        sta gy,x
.r3     rts
.old    !byte 0
.side   cmp #0                  ; a = 0 right, 2 left
        bne +
        inc gx,x
        bne .r3
        inc gxh,x
        rts
+       lda gx,x
        bne +
        dec gxh,x
+       dec gx,x
        rts
.wall   lda gx,x                ; guest x in a wall? the mouse code asks, with place 0 borrowed. carry set = yes
        sta .w
        lda gxh,x
        sta .w+1
        lda gy,x
        sta .w+3
        jsr .lend
        txa
        pha
        jsr solid
        pla
        tax
.lend   php                     ; Amigo and the guest change places
        ldy #3                  ; xl, xh, yf, yl
-       lda .w,y
        pha
        lda xl,y
        sta .w,y
        pla
        sta xl,y
        dey
        bpl -
        plp
        rts
.w      !byte 0,0,0,0

; one pixel on, turn at the end
step    lda gdir,x
        bne .back
        inc gx,x
        bne +
        inc gxh,x
+       lda gxh,x
        bpl .z417
        jmp .stay
.z417
        lda gx,x
        cmp g_max,x
        lda gxh,x
        sbc g_maxh,x
        bcs .z422
        jmp .stay
.z422
        lda #2
        sta gdir,x
        rts
.back   lda gx,x
        bne +
        dec gxh,x
+       dec gx,x
        lda g_min,x
        cmp gx,x
        lda g_minh,x
        sbc gxh,x
        bcs .z434
        jmp .stay
.z434
        lda #0
        sta gdir,x
        rts

; ---------------------------------------------------------------- the garage: a lever, a door, a fox
near    lsr                     ; a = high byte: is Amigo at tmp, tmp2 (half pixels, line)? carry clear = yes
        lda xl
        ror
        clc
        adc #6
        sec
        sbc tmp
        bcs +
        eor #$ff
        adc #1
+       cmp #10
        bcs +
        lda yl
        clc
        adc #10
        sec
        sbc tmp2
        bcs ++
        eor #$ff
        adc #1
++      cmp #14
+       rts

garage  lda door
        beq .shut
        jsr .gem
        lda door
        lsr
        bcs .rolls
        lda bonus               ; open: something good out there in the snow
        beq .r
        lda b_x
        sta tmp
        lda b_y
        sta tmp2
        lda xh
        jsr near
        bcs .r
        dec bonus
        lda d_even+DROWS-1      ; snow where it was
        ldy #0
        jsr .put
        jsr heal
        lda #1                  ; 1000 points
        ldy #2
        jsr score
        lda #3
        jmp startsfx
.shut   lda l_x
        sta tmp
        lda l_y
        sta tmp2
        lda xh
        jsr near
        bcs .r
        inc door
        lda #DROWS-1
        sta drow
        lda l_adr
        sta ptr
        lda l_adr+1
        sta ptr+1
        ldx #3
-       ldy .four,x
        lda l_chr,x
        sta (ptr),y
        dex
        bpl -
        lda #3
.rum    jmp startsfx
.r      rts
.four   !byte 0,1,40,41
.rolls  lda sfx
        bne +
        lda #10
        jsr startsfx
+       lda clock
        and #3
        bne .r
        lda drow                ; one row more
        clc
        adc #DROW0
        tay
        lda rowlo,y
        sta ptr
        sta ptr2
        sta ptr3
        lda rowhi,y
        sta ptr+1
        clc
        adc #>(SCREEN-ATTR)
        sta ptr2+1
        adc #$d8->SCREEN
        sta ptr3+1
        ldx drow
        ldy #38
-       lda (ptr),y
        bpl +
        lda d_col,x
        sta (ptr3),y
        tya
        lsr
        lda d_even,x
        bcc ++
        lda d_odd,x
++      sta (ptr2),y
+       dey
        bpl -
        cpx #8                  ; high enough for a fox
        bne +
        lda #1
        sta gon
        sta gem
        jsr startsfx
+       dec drow
        bpl .r
        inc door
        inc bonus
        lda b_chr+1
        ldy #1
        jsr .put1
        lda b_chr
        ldy #0
        beq .put1
.put    jsr .put1               ; the same char twice
        iny
.put1   pha
        lda b_adr
        sta ptr2
        lda b_adr+1
        sta ptr2+1
        pla
        sta (ptr2),y
        rts

.gem    lda gem
        cmp #1
        bne +
        jmp .mouth
+        cmp #2
        bne .gr
        lda gemt
        beq .lies
        dec gemt
        lsr
        and #15
        tay
        lda #GEMLINE
        sec
        sbc bob,y
        sbc bob,y
        sta gemy
        lda gemdir
        bne .gl
        inc gemx
        bne +
        inc gemx+1
+       lda gemx+1
        beq .gr
        lda gemx
        cmp #<296
        bcc .gr
        inc gemdir
        rts
.gr     rts
.gl     lda gemx+1
        bne +
        lda gemx
        cmp #8
        bcs +
        dec gemdir
        rts
+       lda gemx
        bne +
        dec gemx+1
+       dec gemx
        rts
.lies   lda #GEMLINE
        sta gemy
        lda gemx+1              ; there for the taking: 5000 points
        lsr
        lda gemx
        ror
        clc
        adc #5
        sta tmp
        lda gemy
        sta tmp2
        lda xh
        jsr near
        bcs .gr
        inc gem
        lda #5
        ldy #2
        jsr score
        lda #3
        jmp startsfx
.mouth  lda gy                  ; in front of the nose
        clc
        adc #12
        sta gemy
        lda gdir
        bne +
        clc
        lda gx
        adc #21
        sta gemx
        lda gxh
        adc #0
        sta gemx+1
        rts
+       sec
        lda gx
        sbc #15
        sta gemx
        lda gxh
        sbc #0
        sta gemx+1
        rts

; ---------------------------------------------------------------- called by draw
drawguests
        lda #7
        sta s7_col
        lda #%01101010
        sta s7_mc
        lda #0
        sta s7_exp
        sta .star               ; nobody dizzy yet
        lda g_kind
        bne .y0_676
        jmp .mstars
.y0_676
        ldx #1
.d      lda gon,x
        bne .y0_679
        jmp .dn
.y0_679
        lda gstun,x
        beq +
        inc .star
        jsr .wear
        lda gstun,x             ; wakes up soon: blinks
        cmp #40
        bcs +
        and #4
        bne .dn
+       inx
        inx
        jsr onbit
        dex
        dex
        jsr kindof
        lda k_anim,y
        and clock
        cmp #1
        lda gstun,x
        beq +
        clc                     ; stands still
+       lda #0
        bcc +
        lda #4
+       sta .fr
        lda gdead,x
        cpy #5
        bne +
        lda gslide,x
+       cmp #0
        beq +
        lda #8
        sta .fr
+       lda .fr
        clc
        adc k_frm,y
        adc gdir,x
        ldy lv_slot+2,x
        sta s_ptr,y
        adc #1
        sta s_ptr+1,y
        lda gx,x
        clc
        adc #24
        sta s_x,y
        sta s_x+1,y
        lda gxh,x
        adc #0
        beq +
        bmi +
        inx
        inx
        jsr msbbit
        dex
        dex
        ldy lv_slot+2,x
+       lda gy,x
        clc
        adc #50
        sta s_y,y
        sta s_y+1,y
.dn     dex
        bmi .z732
        jmp .d
.z732
.mstars lda gem                 ; the diamond; with stars at the same time they take turns
        beq .nogem
        cmp #3
        bcs .nogem
        lda .star
        beq +
        lda clock
        lsr
        bcc +
        rts
+       lda clock
        and #16
        cmp #16
        lda #F_GEM
        adc #0
        sta s_ptr+7
        lda clock
        and #4
        beq +
        lda #8                  ; glitters blue and light blue
+       ora #6
        ldy g_kind
        dey
        bne +
        and #8                  ; or pink and purple
        beq ++
        lda #10
        bne +
++      lda #4
+       sta s7_col
        lda #%11101010
        sta s7_mc
        lda gemy
        clc
        adc #50
        sta s_y+7
        lda gemx
        clc
        adc #24
        sta s_x+7
        lda gemx+1
        adc #0
        and #1
        beq .m0
        lda tmp2
        ora #$80
        bne .m1
.m0     lda tmp2
        and #$7f
.m1     sta tmp2
        lda tmp
        ora #$80
        sta tmp
        rts
.nogem  lda lv_foe              ; sparks fly from an angry crab
        cmp #F_CRAB1
        bne .nospark
        lda mgone
        beq .y0_992
        jmp .r2
.y0_992
        lda hp
        cmp #ANGRY+1
        bcc .y0_995
        jmp .r2
.y0_995
        lda #$80
        sta s7_exp
        lda clock
        and #2
        beq +
        lda #6
+       ora #1                  ; white and yellow
        sta s7_col
        lda clock
        lsr
        lsr
        and #3
        clc
        adc #F_SPARKS
        sta s_ptr+7
        lda my
        clc
        adc #50-10
        sta s_y+7
        lda mx
        clc
        adc #12
        sta s_x+7
        lda mxh
        adc #0
        beq +
        lda tmp2
        ora #$80
        sta tmp2
+       lda tmp
        ora #$80
        sta tmp
        rts
.nospark
        lda .star
        bne .r2
        lda bedtime             ; stars over the bed: this way
        beq +
        lda won
        bne .r2
        lda #<290
        sta .wx
        lda #>290
        sta .wx+1
        lda #0
        sta .wx+2
        lda #2
        sta s7_col
        lda #148
        jmp .stars
+
        ldx #1                  ; a mouse that has been barked at sees stars too
-       lda mstate,x
        beq +
        lda mgone,x
        bne +
        lda mx,x
        sta .wx
        lda mxh,x
        sta .wx+1
        lda mdir,x
        sta .wx+2
        lda my,x
        jmp .stars
+       dex
        bpl -
.r2     rts
.star   !byte 0
.fr     !byte 0
.wx     !byte 0,0,0
.wear   lda gx,x
        sta .wx
        lda gxh,x
        sta .wx+1
        lda gdir,x
        sta .wx+2
        lda gy,x
.stars  clc                     ; a = line: round the head, sprite 7
        adc #50-4
        ldy g_kind
        cpy #3
        beq +
        adc #2
+       sta s_y+7
        lda clock
        lsr
        lsr
        and #3
        clc
        adc #F_STARS
        sta s_ptr+7
        lda .wx+2               ; the head is in front
        lsr
        tay
        lda .wx
        clc
        adc .ahead,y
        sta s_x+7
        lda .wx+1
        adc #0
        beq +
        lda tmp2
        ora #$80
        sta tmp2
+       lda tmp
        ora #$80
        sta tmp
        rts
.ahead  !byte 24+5,24-5

; ---------------------------------------------------------------- the angry crab swims after Amigo, through everything but walls
rage    !byte 0,250,230,212,196 ; speed / 256 by hits left
chase   lda clock               ; orange with anger, yellow flashes
        and #14
        cmp #1
        lda #8
        bcs +
        lda #7
+       sta $d02a
        lda mhurt,x             ; the fart still hurts
        cmp #25
        bcs .rest
        ldy hp,x
        lda macc,x
        clc
        adc rage,y
        sta macc,x
        bcc .rest
        lda detour              ; on the other side of a rock: dive under it
        beq +
        dec detour
        lda #1
        bne .vert
+       lda my,x
        cmp yl
        beq .across
        lda #1
        bcc .vert
        lda #-1
.vert   sta .way
        clc
        adc my,x
        sta my,x
        jsr inwall
        bcc .across
        lda my,x                ; a rock: along it to the nearest end
        sec
        sbc .way
        sta my,x
        lda #0
        sta detour
        lda mxh,x
        bne .goleft
        lda mx,x
        cmp #100
        bcc .goright
        cmp #148
        bcc .goleft
        cmp #190
        bcc .goright
.goleft lda mx,x
        bne +
        dec mxh,x
+       dec mx,x
        lda #2
        sta mdir,x
        jsr inwall
        bcs .undor
.rest   rts
.goright
        inc mx,x
        bne +
        inc mxh,x
+       lda #0
        sta mdir,x
        jsr inwall
        bcc .rest
.undol  lda mx,x
        bne +
        dec mxh,x
+       dec mx,x
        rts
.undor  inc mx,x
        bne +
        inc mxh,x
+       rts
.across lda mx,x
        cmp xl
        bne +
        lda mxh,x
        cmp xh
        beq .rest
+       lda mx,x
        cmp xl
        lda mxh,x
        sbc xh
        bcs +
        jsr .goright
        jmp .stuck
+       jsr .goleft
.stuck  lda .hitw               ; stopped by a rock at the same height?
        beq .rest
        lda my,x
        cmp yl
        bne .rest
        lda #40
        sta detour
        rts
.way    !byte 0
.hitw   !byte 0

; is enemy x in a wall? borrows Amigo's place for the question. carry set = yes
inwall  jsr .swap
        txa
        pha
        jsr solid
        pla
        tax
        lda #0
        rol
        sta .hitw
        jsr .swap
        lda .hitw
        lsr
        rts
.swap   ldy xl
        lda mx,x
        sta xl
        sty mx,x
        ldy xh
        lda mxh,x
        sta xh
        sty mxh,x
        ldy yl
        lda my,x
        sta yl
        sty my,x
        rts
