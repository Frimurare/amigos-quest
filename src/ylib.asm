; ---------------------------------------------------------------- what the programs at OVL share (src/yard.asm, src/cellar.asm): flying and running
; objects ox oxh oy od, things of two cells, another picture in the middle of a level, the seconds, sprites
th_n    = LV+140                ; apples or diamonds: how many, column, row, the wall behind
th_c    = LV+141
th_r    = LV+155
th_w1   = LV+169
th_w2   = LV+183
th_k1   = LV+197
th_k2   = LV+211
YSPR    = $5000+(144-64)*64     ; the sprites of the crab and the big rat make room for those of the group
YSAVE   = $c000
copy9   sta .cf+2
        stx .ct+2
        ldy #9
        ldx #0
.cf     lda $ff00,x
.ct     sta $ff00,x
        inx
        bne .cf
        inc .cf+2
        inc .ct+2
        dey
        bne .cf
        rts

; start object x at the edge of the picture it comes from
edgex   lda od,x
        bne +
        lda #<-24
        sta ox,x
        lda #>-24
        sta oxh,x
        rts
+       lda #<320
        sta ox,x
        lda #>320
        sta oxh,x
        rts
; a pixels on; carry set = out of the picture
movex   ldy od,x
        bne .mleft
        clc
        adc ox,x
        sta ox,x
        bcc +
        inc oxh,x
+       lda oxh,x
        cmp #1
        bne .in
        lda ox,x
        cmp #<322
        rts
.in     clc
        rts
.mleft  sta tmp
        lda ox,x
        sec
        sbc tmp
        sta ox,x
        bcs +
        dec oxh,x
+       lda oxh,x
        bpl .in
        lda #<-26
        cmp ox,x                ; carry set when -26 or further out
        rts
; how far object x is from Amigo: tmp across, tmp2 up and down, at most 255
dist    sec
        lda ox,x
        sbc xl
        sta tmp
        lda oxh,x
        sbc xh
        beq +
        cmp #$ff
        bne .big
        lda #0
        sec
        sbc tmp
        bcs .big
        sta tmp
+       lda oy,x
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
; object x in the cloud? carry set = yes
ingas   lda gas
        beq .in
        sec
        lda ox,x
        sbc gasx
        sta tmp
        lda oxh,x
        sbc gasx+1
        tay
        lda tmp
        clc
        adc #19
        sta tmp
        tya
        adc #0
        bne .in
        lda tmp
        cmp #39
        bcs .in
        lda oy,x
        sec
        sbc gasy
        clc
        adc #15
        cmp #31
        bcs .in
        sec
        rts

        !ifndef NOTHINGS {      ; the tank and the office have no diamonds, no bonus room
; ---------------------------------------------------------------- apples and diamonds, two cells each
things  ldx th_n
        dex
.t      lda th,x
        beq +
        jmp .tn
+
        lda th_r,x
        asl
        asl
        asl
        sec
        sbc #6                  ; middle of the thing - 10
        sec
        sbc yl
        bcs +
        eor #$ff
        adc #1
+       cmp #14
        bcs .tn
        lda xh
        lsr
        lda xl
        ror
        clc
        adc #2                  ; + 6 - 4
        sta tmp
        lda th_c,x
        asl
        asl
        sec
        sbc tmp
        bcs +
        eor #$ff
        adc #1
+       cmp #10
        bcs .tn
        inc th,x
        inc nth
        ldy th_r,x
        lda rowlo,y
        sta ptr
        sta ptr3
        lda rowhi,y
        clc
        adc #>(SCREEN-ATTR)
        sta ptr+1
        adc #$d8->SCREEN
        sta ptr3+1
        ldy th_c,x
        lda (ptr3),y
        sta tmp2                ; its colour
        lda th_w1,x
        sta (ptr),y
        lda th_k1,x
        sta (ptr3),y
        iny
        lda th_w2,x
        sta (ptr),y
        lda th_k2,x
        sta (ptr3),y
        lda #3
        jsr startsfx
        ldy #3
        lda lv_kind
        cmp #5
        beq .apple
        lda tmp2                ; blue 500, red 200
        and #7
        cmp #6
        lda #5
        bcs +
        lda #2
+       jmp score
.apple  lda #1
        jsr score
        jmp found
.tn     dex
        bmi +
        jmp .t
+       rts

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

; the seconds, 3 x 5 cells at column 18, row 3: only the colours change
digit   ldx csec
        lda d_bits,x
        sta tmp
        lda d_bits+9,x
        sta tmp2
        ldx #14
-       ldy d_at,x
        lda #8                  ; black
        lsr tmp2
        ror tmp
        bcc +
        lda #8+2
        ldy csec
        cpy #4
        bcs ++
        lda #8+7                ; the last three are yellow
++      ldy d_at,x
+       sta $d800+3*40+DIGCOL,y
        dex
        bpl -
        rts
d_at    !byte 0,1,2,40,41,42,80,81,82,120,121,122,160,161,162
;             0      1      2      3      4      5      6      7      8      bit 0 = lower right ... bit 14 = upper left
!macro dl .v { !byte <.v }
!macro dh .v { !byte >.v }
d_bits  +dl %000000000000000
        +dl %010110010010111
        +dl %111001111100111
        +dl %111001111001111
        +dl %101101111001001
        +dl %111100111001111
        +dl %111100111101111
        +dl %111001001001001
        +dl %111101111101111
        +dh %000000000000000
        +dh %010110010010111
        +dh %111001111100111
        +dh %111001111001111
        +dh %101101111001001
        +dh %111100111001111
        +dh %111100111101111
        +dh %111001001001001
        +dh %111101111101111

        }
px      = $30
pxh     = $31
py      = $32

place   lda ox,x
        sta px
        lda oxh,x
        sta pxh
        lda oy,x
        clc
        adc #50
        sta py
        rts
; sprite x: picture a at px, py
spr     sta s_ptr,x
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
        beq +
        lda s_msb
        ora bits,x
        sta s_msb
+       lda py
        sta s_y,x
        lda s_on
        ora bits,x
        sta s_on
.hide   rts
bits    !byte 1,2,4,8,16,32,64,128
; three stars round the head of object x, sprite 7
starsat jsr place
        lda py
        sec
        sbc #5
        sta py
        lda px
        clc
        adc #4
        sta px
        bcc +
        inc pxh
+       txa
        pha
        lda clock
        lsr
        lsr
        and #3
        clc
        adc #F_STARS
        ldx #7
        jsr spr
        pla
        tax
        rts
