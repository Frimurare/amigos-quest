; ---------------------------------------------------------------- the living room late in the evening, group 11. Assembled by itself for OVL ($b000).
; lv_kind 19: the robot vacuum cleaner has eaten three bones. It charges at Amigo when it sees him on the floor. Push a sock down from the furniture: it
; chokes on it, and he who jumps on it then gets a bone out of it. The television shows what it thinks and how many bones there are in it.
; Dust rats drift down from the ceiling. Picture tools/robot.py, sprites tools/robspr.py
        !to "build/rob.bin", plain
        !source "build/robmain.inc"
        !source "build/rob_frames.inc"
NOTHINGS = 1
px      = $30
pxh     = $31
py      = $32
FLOORY  = 163
TOPY    = FLOORY+9              ; the back of the robot
TVC     = 30                    ; as in tools/living.py
TVR     = 9
SEATY   = 18*8-21
NSOCK   = 4
NBONE   = 3
        * = OVL
        jmp vload
        jmp vleave
        jmp vinit
        jmp vframe
        jmp vdraw
        jmp rinit
        jmp DASH+3

P_SPR   = 4                     ; place in the list at PACKED
P_RDASH = 6
ROB     = 2                     ; the objects: 0 and 1 dust rats, the robot, the sock or the bone
THG     = 3

vload   lda #>YSPR
        ldx #>YSAVE
        jsr copy9
        ldy #P_SPR
        lda #>YSPR
        jmp blob
rinit   ldy #P_RDASH
        jmp dashon
vleave  lda #0
        sta $d027
        sta $d029
        sta $d02b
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
        lda #NBONE
        sta inside
        clc
        adc nitems
        sta left
        lda #FLOORY
        sta oy+ROB
        lda #<DOCKX
        sta ox+ROB
        lda #>DOCKX
        sta oxh+ROB
        lda #150
        sta rst
        sta dt
        lda #255
        sta dt+1
        sta face
        sta bones
        lda #120
        sta hc
        ldx #NSOCK-1
-       jsr drawsk
        dex
        bpl -
        rts

v_vars
ouch    !byte 0
ox      !fill 4,0
oxh     !fill 4,0
oy      !fill 4,0
oyf     !fill 4,0
ovf     !fill 4,0
ovl     !fill 4,0
od      !fill 4,0               ; 0 right, 2 left
os      !fill 2,0               ; dust rats: 0 none, 1 drifts, 2 sits, 3 leaps, 4 dead
ot      !fill 2,0
dt      !fill 2,0               ; frames / 2 until the next one
rs      !byte 0                 ; robot: 0 in its dock, 1 cleans, 2 has seen him, 3 charges, 4 chokes, 5 has hit the wall, 6 goes home
rst     !byte 0                 ; frames left of that
rfr     !byte 0
odx     !byte 0                 ; how far it went in this frame
inside  !byte 0                 ; bones in it
riding  !byte 0
rtm     !byte 0                 ; how long he has been riding
thr     !byte 0                 ; thrown: his speed
thrf    !byte 0
tk      !byte 0                 ; 0 nothing, 1 a sock in the air, 2 on the floor, 3 a bone in the air, 4 on the floor
tt      !byte 0
skt     !fill NSOCK,0           ; socks: 0 is there, otherwise frames / 4 until there is a new one
face    !byte 0                 ; what is on the television now
bones   !byte 0
hc      !byte 0
pgr     !byte 0
bnc     !byte 0
rnd     !byte 0
v_end
DOCKX   = 266

vframe  lda #0
        sta ouch
        sta odx
        jsr sofa
        jsr fire
        jsr robot
        jsr ride
        jsr thing
        jsr socks
        jsr dust
        jsr tv
        lda ground
        sta pgr
        lda won
        bne .r
        lda ouch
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

; ---------------------------------------------------------------- the sofa, as in src/living.asm: hold up when he comes down and he goes higher every time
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

FIRE    = SCREEN+20*40+2
fire    lda clock
        and #15
        bne .rf
        lda clock
        lsr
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

; ---------------------------------------------------------------- the robot
; how far from its middle to Amigo's, in half pixels. carry set = he is to the right
rdiff   lda oxh+ROB
        sta tmp
        lda ox+ROB
        clc
        adc #24
        sta tmp2
        lda tmp
        adc #0
        lsr
        ror tmp2
half    lda xh                  ; the middle of Amigo, in half pixels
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
; is he in front of it, with his feet on the floor, not further away than y? carry set = yes
sees    sty .sn+1
        lda yl
        cmp #FLOORY
        bne .notin
        lda riding
        ora safe
        bne .notin
        jsr rdiff
        pha
        lda #0
        bcs +
        lda #2
+       eor od+ROB
        tay
        pla
        cpy #0
        bne .notin
.sn     cmp #0
        bcs .notin
        sec
        rts
.notin  clc
        rts

robot   ldy rs
        lda r_jh,y
        pha
        lda r_jl,y
        pha
        rts
r_jl    !byte <(rdock-1),<(rclean-1),<(rsaw-1),<(rcharge-1),<(rchoke-1),<(rbonk-1),<(rhome-1)
r_jh    !byte >(rdock-1),>(rclean-1),>(rsaw-1),>(rcharge-1),>(rchoke-1),>(rbonk-1),>(rhome-1)

rdock   lda inside              ; asleep for ever when there is nothing left in it
        beq .rr
        dec rst
        bne .rr
        lda #2
        sta od+ROB
toclean lda #1
        sta rs
        lda #8
        jmp startsfx
.rr     rts

; it cleans: to and fro along the floor. Faster the fewer bones it has left
rclean  lda bark                ; an obstacle! It turns round
        cmp #17
        bne .nobark
        jsr rdiff
        cmp #60
        bcs .nobark
        jsr away
        lda #8
        jsr startsfx
.nobark ldx #ROB                ; and it runs from the cloud
        jsr ingas
        bcc .nogas
        jsr away
        lda #3
        sta rs
        lda #10
        jmp startsfx
.nogas  ldy #75
        jsr sees
        bcc .cruise
        lda #2
        sta rs
        lda #30
        sta rst
        lda #12
        jmp startsfx
.cruise ldy inside
        lda cl_lo,y
        ldx cl_hi,y
        jsr rmove
        bcc .rr
        lda od+ROB
        eor #2
        sta od+ROB
        rts
cl_lo   !byte <440,<400,<340,<280
cl_hi   !byte >440,>400,>340,>280
ch_lo   !byte <680,<660,<620,<580
ch_hi   !byte >680,>660,>620,>580

; turns its back on him
away    jsr rdiff
        lda #2
        bcs +
        lda #0
+       sta od+ROB
        rts
; x, a / 256 pixels on, carry set = at the wall
rmove   clc
        adc rfr
        sta rfr
        txa
        adc #0
        sta odx
        ldx #ROB
        jsr movex
        lda od+ROB
        beq .rgt
        lda oxh+ROB
        bmi .atl
        bne .inside
        lda ox+ROB
        cmp #4
        bcs .inside
.atl    lda #4
        ldy #0
        beq .stop
.rgt    lda oxh+ROB
        beq .inside
        lda ox+ROB
        cmp #<DOCKX
        bcc .inside
        lda #<DOCKX
        ldy #>DOCKX
.stop   sta ox+ROB
        sty oxh+ROB
        sec
        rts
.inside clc
        rts

rsaw    dec rst                 ; stands still, red eyes: now he has half a second
        bne .rq
        lda #3
        sta rs
        lda #10
        jmp startsfx
.rq     rts

rcharge ldy inside
        lda ch_lo,y
        ldx ch_hi,y
        jsr rmove
        bcc .rq
        lda #5
        sta rs
        lda #50
        sta rst
        lda #10
        jmp startsfx

rbonk   dec rst
        bne .rq
        lda od+ROB
        eor #2
        sta od+ROB
        jmp toclean

rchoke  dec rst
        beq .over
        lda rst                 ; coughs
        and #31
        bne .rq
        lda #10
        jmp startsfx
.over   jmp toclean

rhome   lda #0                  ; nothing left in it: home, to sleep
        sta od+ROB
        lda #<300
        ldx #>300
        jsr rmove
        bcc .rq
        lda #0
        sta rs
        rts

; ---------------------------------------------------------------- Amigo and the robot: he rides on it, or it runs into him
ride    lda riding
        bne *+5
        jmp .walks
        jsr rdiff
        cmp #18
        bcc *+5
        jmp .off
        lda yl
        cmp #TOPY-21
        bne .off
        lda odx                 ; goes along
        beq .stay
        lda od+ROB
        bne .left
        clc
        lda xl
        adc odx
        sta xl
        bcc +
        inc xh
+       lda xh
        beq .stay
        lda xl
        cmp #<296
        bcc .stay
        lda #<296
        sta xl
        bne .stay
.left   sec
        lda xl
        sbc odx
        sta xl
        bcs .stay
        dec xh
        bpl .stay
        lda #0
        sta xl
        sta xh
.stay   lda rs                  ; it does not like that, but only when it is awake
        cmp #1
        beq +
        cmp #3
        bne .held
+       inc rtm
        lda rtm
        cmp #80
        bne +
        lda #8                  ; a warning
        jsr startsfx
+       lda rtm
        cmp #110
        bcc .held
        lda #<-1700             ; and up he goes
        sta thrf
        lda #>-1700
        sta thr
        lda #7
        jsr startsfx
        lda #0
        sta ground
        beq .off
.held   lda #1
        sta ground
        lda #0
        sta vyf
        sta vyl
        rts
.off    lda #0
        sta riding
        rts
.walks  jsr flung
        lda ground
        beq *+5
        jmp .side
        lda vyl
        bpl *+5
        jmp .side
        lda oldfeet             ; lands on it?
        cmp #TOPY+3
        bcs .side
        lda yl
        clc
        adc #21
        cmp #TOPY
        bcc .side
        jsr rdiff
        cmp #18
        bcs .side
        lda #TOPY-21
        sta yl
        lda #0
        sta yf
        sta rtm
        lda rs
        cmp #4
        beq .pump
.sits   lda #1
        sta riding
        bne .held
.pump   lda tk                  ; it chokes: out with a bone
        bne .sits
        lda inside
        beq .sits
        dec inside
        lda #3
        sta tk
        lda #14
        sta tt
        lda #60
        sta rst
        lda ox+ROB
        clc
        adc #12
        sta ox+THG
        lda oxh+ROB
        adc #0
        sta oxh+THG
        lda #150
        sta oy+THG
        lda #<-1450
        sta ovf+THG
        lda #>-1450
        sta ovl+THG
        jsr hat
        and #2
        sta od+THG
        lda #<-900              ; and he bounces
        sta vyf
        lda #>-900
        sta vyl
        lda #0
        sta ground
        lda #4
        jmp startsfx
.side   lda rs                  ; does it run into him?
        beq .rn
        cmp #4
        bcs .rn
        lda yl
        cmp #TOPY-21+5
        bcc .rn
        jsr rdiff
        cmp #17
        bcs .rn
        lda #1
        sta ouch
.rn     rts

; thrown by the robot: main.asm brakes everybody who does not hold up, so the rest of the way is added here
flung   lda thr
        beq .fr_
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
.fr_    rts

; ---------------------------------------------------------------- what flies about: a sock on its way down, a bone out of the robot
thing   lda tk
        beq .rn
        ldx #THG
        and #1
        beq .lies
        jsr drop
        lda #1
        jsr movex
        lda oxh+THG             ; stays in the room
        beq .nearl
        bmi .tor
        lda ox+THG
        cmp #<290
        bcc .height
        lda #2
        bne .tset
.nearl  lda ox+THG
        cmp #6
        bcs .height
.tor    lda #0
.tset   sta od+THG
.height lda oy+THG
        cmp #FLOORY
        bcc .air
        lda #FLOORY
        sta oy+THG
        inc tk
.air
.lies   lda tt
        beq +
        dec tt
        jmp .eats
+       lda tk                  ; Amigo takes the bone
        cmp #3
        bcc .eats
        jsr dist
        lda tmp
        cmp #17
        bcs .eats
        lda tmp2
        cmp #17
        bcs .eats
        lda #0
        sta tk
        inc SCREEN+27           ; one bone more, two digits
        lda SCREEN+27
        cmp #DIGIT0+10
        bcc +
        lda #DIGIT0
        sta SCREEN+27
        inc SCREEN+26
+       lda #5
        ldy #3
        jsr score
        lda #3
        jsr startsfx
        lda inside
        bne +
        lda #6                  ; that was the last one in it
        sta rs
+       jmp found
.eats   lda rs                  ; the robot takes what lies in its way
        cmp #1
        beq +
        cmp #3
        bne .rt
+       lda oy+THG
        cmp #152
        bcc .rt
        lda oxh+THG             ; the middle of it, in half pixels
        lsr
        lda ox+THG
        ror
        clc
        adc #6
        pha
        lda oxh+ROB
        lsr
        lda ox+ROB
        ror
        clc
        adc #12
        sta tmp
        pla
        sec
        sbc tmp
        bcs +
        eor #$ff
        adc #1
+       cmp #14
        bcs .rt
        ldy tk
        lda #0
        sta tk
        cpy #3
        bcs .back
        lda #4                  ; a sock: it chokes
        sta rs
        lda #225
        sta rst
        lda #10
        jmp startsfx
.back   inc inside              ; a bone: down it goes again
        lda #12
        jmp startsfx
.rt     rts

; object x falls. a = the line of its feet before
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

; ---------------------------------------------------------------- the socks on the furniture. Touch one and it falls down
socks   ldx #NSOCK-1
.sk     lda skt,x
        beq .there
        lda clock
        and #3
        bne .sn2
        dec skt,x
        bne .sn2
        jsr drawsk              ; a new one
        jmp .sn2
.there  lda tk
        bne .sn2
        lda sk_row,x
        asl
        asl
        asl
        sec
        sbc #10                 ; the middle of it - 10
        sec
        sbc yl
        bcs +
        eor #$ff
        adc #1
+       cmp #16
        bcs .sn2
        lda sk_col,x
        asl
        asl
        adc #4
        sta tmp2
        jsr half
        cmp #9
        bcs .sn2
        lda #170                ; down with it
        sta skt,x
        jsr wipesk
        lda sk_col,x
        asl
        asl
        asl
        ldy #0
        bcc +
        iny
+       sec
        sbc #4
        sta ox+THG
        tya
        sbc #0
        sta oxh+THG
        lda sk_row,x
        asl
        asl
        asl
        sec
        sbc #13
        sta oy+THG
        lda dir
        sta od+THG
        lda #<-600
        sta ovf+THG
        lda #>-600
        sta ovl+THG
        lda #1
        sta tk
        lda #2
        jsr startsfx
.sn2    dex
        bmi *+5
        jmp .sk
        rts
; sock x there (drawsk) or only the wall (wipesk), 2 x 2 cells
drawsk  ldy #3
-       lda so_c,y
        sta four,y
        dey
        bpl -
        bmi .cells
wipesk  ldy #3
        lda wall_c
-       sta four,y
        dey
        bpl -
.cells  ldy sk_row,x
        dey
        lda rowlo,y
        sta ptr
        sta ptr3
        lda rowhi,y
        clc
        adc #>(SCREEN-ATTR)
        sta ptr+1
        adc #$d8->SCREEN
        sta ptr3+1
        ldy sk_col,x
        stx tmp
        ldx #0
-       lda four,x
        sta (ptr),y
        lda so_k,x
        sta (ptr3),y
        iny
        inx
        cpx #4
        beq +
        cpx #2
        bne -
        tya
        clc
        adc #38
        tay
        bcc -
+       ldx tmp
        rts
four    !fill 4,0

; ---------------------------------------------------------------- dust rats drift down from the ceiling, sit for a while and leap on. Below the table they are gone
dust    ldx #1
.d      lda os,x
        beq .none
        jsr drat
.dn     dex
        bpl .d
        rts
.none   lda clock
        and #1
        bne .dn
        dec dt,x
        bne .dn
        lda #1
        sta os,x
        jsr hat
        and #3
        tay
        lda dx_,y
        sta ox,x
        lda #0
        sta oxh,x
        sta ovf,x
        sta ovl,x
        sta oyf,x
        lda #20
        sta oy,x
        lda #0
        sta ot,x
        beq .dn
dx_     !byte 84,184,234,116

drat    cmp #1
        beq .drifts
        cmp #2
        beq .sit
        cmp #3
        beq .leaps
        jsr drop                ; dead
        jmp .low
.drifts lda clock
        and #1
        beq *+5
        jmp .meets
        inc ot,x
        lda ot,x                ; to and fro
        and #32
        lsr
        lsr
        lsr
        lsr
        sta od,x
        lda #1
        jsr movex
        inc oy,x
        lda oy,x
        clc
        adc #21
        and #7
        bne .low
        jsr ounder
        beq .low
.lands  lda #2
        sta os,x
        lda #90
        sta ot,x
        bne .meets
.sit    dec ot,x
        bne .meets
        jsr hat
        and #2
        sta od,x
.off_   lda #3
        sta os,x
        lda #<-1000
        sta ovf,x
        lda #>-1000
        sta ovl,x
        bne .meets
.leaps  lda #1
        jsr movex
        jsr drop
        sta oldf
        lda ovl,x
        bmi .low
        lda oy,x
        clc
        adc #21
        and #$f8
        cmp oldf
        bcc .low
        sta oldf
        jsr ounder
        beq .low
        lda oldf
        sec
        sbc #21
        sta oy,x
        jmp .lands
.low    lda oy,x                ; gone in the dark below
        cmp #134
        bcc +
.gone   lda #0
        sta os,x
        jsr hat
        and #63
        adc #90
        sta dt,x
        rts
+       lda oxh,x
        bmi .gone
        beq .meets
        lda ox,x
        cmp #40
        bcs .gone
.meets  lda os,x
        cmp #4
        bcc *+5
        jmp .rd
        jsr ingas
        bcs .dies
        jsr dist
        lda bark                ; a bark blows it away
        cmp #17
        bne .near
        lda tmp
        cmp #70
        bcs .near
        lda tmp2
        cmp #30
        bcs .near
        sec
        lda ox,x
        sbc xl
        lda oxh,x
        sbc xh
        lda #0
        bcs +
        lda #2
+       sta od,x
        lda #3
        sta os,x
        lda #<-800
        sta ovf,x
        lda #>-800
        sta ovl,x
        rts
.near   lda tmp
        cmp #16
        bcs .rd
        lda tmp2
        cmp #16
        bcs .rd
        lda ground
        bne .bite
        lda oy,x                ; from above?
        sec
        sbc yl
        bcc .bite
        cmp #3
        bcc .bite
        ldy vyl
        bmi .rd
        lda #<-900
        sta vyf
        lda #>-900
        sta vyl
.dies   lda #4
        sta os,x
        lda #<-500
        sta ovf,x
        lda #>-500
        sta ovl,x
        lda #4
        jsr startsfx
        lda #3
        ldy #3
        jmp score
.bite   lda tmp
        cmp #13
        bcs .rd
        lda tmp2
        cmp #10
        bcs .rd
        lda #1
        sta ouch
.rd     rts
oldf    !byte 0

; ---------------------------------------------------------------- the television: the face of the robot, the bones in it, and now and then a hint
tv      lda clock
        and #1
        bne +
        dec hc
+       ldy rs
        lda t_face,y
        cpy #1
        bne .shows
        ldy inside
        beq .shows
        ldy hc                  ; one second and a half out of five
        cpy #90
        bcs .shows
        lda #4*60
.shows  cmp face
        beq .same
        sta face
        clc
        adc #<fz_c
        sta .c+1
        lda #>fz_c
        adc #0
        sta .c+2
        lda .c+1
        clc
        adc #30
        sta .k+1
        lda .c+2
        adc #0
        sta .k+2
        lda #<(SCREEN+TVR*40+TVC)
        sta .s+1
        sta .q+1
        lda #>(SCREEN+TVR*40+TVC)
        sta .s+2
        lda #>($d800+TVR*40+TVC)
        sta .q+2
        ldx #0
.row    ldy #0
.c      lda fz_c,x
.s      sta SCREEN,y
.k      lda fz_k,x
.q      sta $d800,y
        inx
        iny
        cpy #6
        bne .c
        lda .s+1
        clc
        adc #40
        sta .s+1
        sta .q+1
        bcc +
        inc .s+2
        inc .q+2
+       cpx #30
        bne .row
.same   lda inside              ; the lowest line: the bones in its belly
        cmp bones
        beq .rtv
        sta bones
        sta tmp
        ldx #0
.b      lda fz_c                ; black
        sta tmp2
        ldy fz_c
        lda tmp
        beq +
        dec tmp
        lda fb_c
        sta tmp2
        ldy fb_c+1
+       tya
        sta SCREEN+(TVR+5)*40+TVC+1,x
        lda tmp2
        sta SCREEN+(TVR+5)*40+TVC,x
        lda fb_k
        sta $d800+(TVR+5)*40+TVC,x
        sta $d800+(TVR+5)*40+TVC+1,x
        inx
        inx
        cpx #6
        bne .b
.rtv    rts
t_face  !byte 0,60,120,120,180,180,0

; ---------------------------------------------------------------- sprites, after draw. 2-5: the dust rats, below them the robot. 7: sock, bone or stars
vdraw   lda #0
        sta $d027
        sta $d029
        sta $d02b
        lda #15
        sta scol+2
        sta scol+4
        ldx #1
.dr     lda os,x
        beq .nodr
        jsr place
        lda ot,x                ; trembles before it leaps
        cmp #24
        bcs +
        lda os,x
        cmp #2
        bne +
        lda clock
        and #2
        beq +
        inc px
        bne +
        inc pxh
+       lda clock
        lsr
        lsr
        lsr
        and #2
        clc
        adc #F_DUST
        pha
        txa
        tay
        asl
        clc
        adc #2
        tax
        pla
        jsr spr
        inx
        lda s_ptr-1,x
        clc
        adc #1
        jsr spr
        tya
        tax
.nodr   dex
        bpl .dr
; the robot
        ldy rs
        lda r_col,y
        sta scol+8
        sta scol+10
        lda #0
        cpy #4
        beq .open
        cpy #0
        beq .fr
        cpy #5
        beq .fr
        lda clock
        and #4
        beq .fr
        lda #8
        bne .fr
.open   lda #16
.fr     clc
        adc od+ROB
        adc od+ROB
        adc #F_ROBOT
        sta s_ptr+8
        adc #1
        sta s_ptr+9
        adc #1
        sta s_ptr+10
        adc #1
        sta s_ptr+11
        lda #0
        cpy #4                  ; shakes when it chokes, or when it is going to throw him off
        beq .shk
        cpy #2
        beq .shk
        ldx riding
        beq .noshk
        ldx rtm
        cpx #80
        bcc .noshk
.shk    lda clock
        and #2
.noshk  clc
        adc ox+ROB
        sta tmp
        lda oxh+ROB
        adc #0
        sta tmp2
        lda tmp
        clc
        adc #24
        sta s_x+8
        sta s_x+9
        lda tmp2
        adc #0
        beq +
        lda #%00001100
+       sta l_msb
        lda tmp
        clc
        adc #48
        sta s_x+10
        sta s_x+11
        lda tmp2
        adc #0
        beq +
        lda l_msb
        ora #%00110000
        sta l_msb
+       lda #FLOORY+50
        sta s_y+8
        sta s_y+9
        sta s_y+10
        sta s_y+11
        lda #%00111100
        sta l_on
; sprite 7
        lda tk
        beq .stars
        ldy #7
        cmp #3
        bcs +
        ldy #14
+       sty s7_col
        lda #%11101010
        sta s7_mc
        ldx #THG
        jsr place
        ldy tk
        lda #F_SOCK
        cpy #3
        bcc ++
        lda #F_BONE
        cpy #4
        beq ++
        lda clock
        lsr
        lsr
        lsr
        lda #F_BONE
        adc #0
++      ldx #7
        jmp spr
.stars  lda #%01101010
        sta s7_mc
        lda #7
        sta s7_col
        lda rs
        cmp #4
        bne .rv
        ldx #ROB
        jsr place
        lda px
        clc
        adc #12
        sta px
        bcc +
        inc pxh
+       lda py
        sec
        sbc #8
        sta py
        lda clock
        lsr
        lsr
        and #3
        clc
        adc #F_STARS
        ldx #7
        jmp spr
.rv     rts
r_col   !byte 11,5,2,2,7,7,5

        !zone z_ylib {
        !source "src/ylib.asm"
        }
        !source "build/rob_tiles.inc"
        !if * > $c000 { !error "too long: the evening in the living room" }
!warn "robot ends at ", *
