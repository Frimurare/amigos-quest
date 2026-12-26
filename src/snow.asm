; ---------------------------------------------------------------- the garden: snow falls, the blower digs a tunnel, once per frame after draw
; phase 0 the blower waits, 1 it runs, 2 gone: the mice come out of the snow
BLOW0   = 64                    ; where it stands
DIG0    = 14                    ; the drift: columns and rows of the tunnel
DIG1    = 30
DIGR    = 17
DIGN    = 6
s_char  = LV+106                ; what is behind the snow, one char and colour for each row
s_colr  = LV+112
SAVED   = $c000-SCREEN          ; the snow that is gone, kept for a new game

snowinit                        ; last in startlevel
        lda lv_kind
        cmp #2
        bne .r
        lda #0
        sta phase
        sta bxh
        lda #BLOW0
        sta bx
        ldx #1                  ; the mice are still in the snow
        stx mgone
        stx mgone+1
        lda #8                  ; orange
        sta $d02a
        sta $d02c
-       lda dug                 ; fill the tunnel again
        beq .r
        dec dug
        lda dug
        clc
        adc #DIG0
        tay
        ldx #DIGN-1
--      jsr cell
        lda (ptr2),y
        sta (ptr),y
        jsr attr
        lda #3
        sta (ptr),y
        dex
        bpl --
        bmi -
.r      rts

; row x of the tunnel -> ptr = screen, ptr2 = the saved snow
cell    lda t_lo,x
        sta ptr
        sta ptr2
        lda t_hi,x
        sta ptr+1
        clc
        adc #>SAVED
        sta ptr2+1
        rts
attr    lda ptr+1               ; screen -> attributes
        sec
        sbc #>(SCREEN-ATTR)
        sta ptr+1
        rts
t_lo    !for i,0,DIGN-1 { !byte <(SCREEN+(DIGR+i)*40) }
t_hi    !for i,0,DIGN-1 { !byte >(SCREEN+(DIGR+i)*40) }

snow    lda lv_kind
        cmp #2
        bne .r
        lda clock               ; big flakes fall faster than small ones
        and #1
        bne +
        ldy #0
        jsr .fall
+       lda clock
        and #3
        bne +
        ldy #16
        jsr .fall
+       lda phase
        beq .waits
        cmp #2
        bcs .r
        jmp .runs
.waits  lda yl                  ; Amigo at the handles?
        cmp #150
        bcc .show
        lda xh
        bne .show
        lda xl
        clc
        adc #20
        cmp #BLOW0
        bcc .show
        inc phase
        lda #1                  ; white snow from the chute
        sta $d02d
        ldy #3
        lda #2
        jsr score
.show   lda clock               ; the engine shakes
        and #2
        ldx phase
        bne +
        lda #0
+       lsr
        clc
        adc #163+50
        ldx #3
-       sta s_y+2,x
        dex
        bpl -
        lda clock
        and #4
        lsr
        ldx phase
        bne +
        lda #0
+       clc
        adc #F_BLOWA
        sta s_ptr+2
        adc #1
        sta s_ptr+3
        adc #3
        sta s_ptr+4
        adc #1
        sta s_ptr+5
        lda s_msb
        and #%11
        sta s_msb
        lda s_on
        and #%11
        ora #%111100
        sta s_on
        lda bx
        clc
        adc #24
        sta s_x+2
        sta s_x+3
        lda bxh
        adc #0
        beq +
        lda s_msb
        ora #%1100
        sta s_msb
+       lda bx
        clc
        adc #48
        sta s_x+4
        sta s_x+5
        lda bxh
        adc #0
        beq .x
        lda s_msb
        ora #%110000
        sta s_msb
.x      rts

.runs   inc bx
        bne +
        inc bxh
+       lda sfx
        bne +
        lda #6                  ; it sounds like something Amigo does
        jsr startsfx
+       lda bx                  ; the auger is 44 pixels ahead
        clc
        adc #44
        sta tmp
        lda bxh
        adc #0
        lsr
        lda tmp
        ror
        lsr
        lsr
        sec
        sbc #DIG0
        bcc .nodig
        cmp dug
        beq .nodig
        bcc .nodig
        lda dug
        cmp #DIG1-DIG0
        bcs .nodig
        adc #DIG0
        tay
        inc dug
        ldx #DIGN-1
-       jsr cell
        lda (ptr),y
        sta (ptr2),y
        lda s_char,x
        sta (ptr),y
        lda ptr+1
        pha
        clc
        adc #$d8->SCREEN
        sta ptr+1
        lda s_colr,x
        sta (ptr),y
        pla
        sta ptr+1
        jsr attr
        lda #0
        sta (ptr),y
        dex
        bpl -
.nodig  lda bxh                 ; out of the picture?
        beq .on
        lda bx
        cmp #<322
        bcc .on
        inc phase
        lda sprcol+6
        sta $d02d
        lda lv_foec
        sta $d02a
        lda lv_foec+1
        sta $d02c
        lda #0
        sta mgone
        sta mgone+1
        lda #90                 ; do not bite at once
        sta safe
        lda #2                  ; from the right to the left
        sta mdir
        sta mdir+1
        rts
.on     jsr .show
        lda bx                  ; the snow flies
        clc
        adc #24+34
        sta s_x+6
        lda bxh
        adc #0
        beq +
        lda s_msb
        ora #$40
        sta s_msb
+       lda clock
        and #7
        eor #$ff
        clc
        adc #163+50-10
        sta s_y+6
        ldy #F_CLOUD+1
        lda clock
        and #8
        beq +
        ldy #F_PUFF+1
+       sty s_ptr+6
        lda s_on
        ora #$40
        sta s_on
        rts

.fall   tya                     ; 16 bytes of the moving chars roll down one line
        pha
        jsr ringptr
        pla
        clc
        adc ptr
        sta ptr
        bcc +
        inc ptr+1
+       ldy #15
        lda (ptr),y
        pha
-       dey
        lda (ptr),y
        iny
        sta (ptr),y
        dey
        bne -
        pla
        sta (ptr),y
        rts
bx      !byte 0
bxh     !byte 0
dug     !byte 0
