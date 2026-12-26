; ---------------------------------------------------------------- the conservatory (lv_kind 3), once per frame: the fire burns, the stove is hot, the bed is the way out
FIRE    = SCREEN+18*40+26       ; the window of the stove, 2 x 3 chars, four pictures from lv_ring on
STOVEY  = 17*8-21
home    lda lv_kind
        cmp #3
        bne .r
        lda clock
        and #7
        bne .hot
        lda clock
        lsr
        lsr
        lsr
        and #3
        tax
        lda lv_ring
        clc
        adc .six,x
        ldx #0
-       ldy .cell,x
        sta FIRE,y
        adc #1
        inx
        cpx #6
        bne -
        clc
.hot    lda won
        bne .r
        lda ground
        beq .r
        lda xh
        bne .bed
        lda yl
        cmp #STOVEY
        bne .r
        lda xl
        cmp #186
        bcc .r
        cmp #223
        bcs .r
        lda #<LEAPV             ; ouch: up again
        sta vyf
        lda #>LEAPV
        sta vyl
        lda #0
        sta ground
        lda safe
        bne .r
        jmp hurt2
.bed    lda bedtime
        beq .r
        lda yl
        cmp #163
        bne .r
        lda xl
        cmp #<278
        bcc .r
        lda #<283               ; curls up
        sta xl
        lda #157
        sta yl
        lda #0
        sta dir
        sta safe
        sta anim
        sta bark
        sta pose
        lda #2
        sta idle+1
        inc won
.r      rts
hurt2   jsr hurt
        rts
.six    !byte 0,6,12,18
.cell   !byte 0,1,40,41,80,81
bedtime !byte 0                 ; everything found: to bed
