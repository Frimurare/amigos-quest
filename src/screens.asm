; ---------------------------------------------------------------- unpacker, see tools/pack.py. u_src, u_dst set
u_src   = $61
u_dst   = $63
u_cp    = $65
unpack  ldy #0
.next   lda (u_src),y
        beq .end
        inc u_src
        bne +
        inc u_src+1
+       cmp #128
        bcs .copy
        tax
.lit    lda (u_src),y
        sta (u_dst),y
        inc u_src
        bne +
        inc u_src+1
+       inc u_dst
        bne +
        inc u_dst+1
+       dex
        bne .lit
        beq .next
.copy   cmp #192
        bcs .far
        sbc #125                ; carry is clear: minus 126
        tax
        lda u_dst
        clc
        sbc (u_src),y
        sta u_cp
        lda u_dst+1
        sbc #0
        sta u_cp+1
        jmp .off
.far    sbc #189
        tax
        sec
        lda u_dst
        sbc (u_src),y
        sta u_cp
        inc u_src
        bne +
        inc u_src+1
+       lda u_dst+1
        sbc (u_src),y
        sta u_cp+1
.off    inc u_src
        bne .cl
        inc u_src+1
.cl     lda (u_cp),y
        sta (u_dst),y
        inc u_cp
        bne +
        inc u_cp+1
+       inc u_dst
        bne +
        inc u_dst+1
+       dex
        bne .cl
        beq .next
.end    rts

; ---------------------------------------------------------------- title: picture (screen $5c00, bitmap $6000), tune, until fire
TITLEP  = $8000
FACEP   = $9f00
FACE    = $d000
title   lda #<n_title
        jsr load
        sei
        lda #>FACEP             ; it may be the second time
        sta .fcopy+2
        lda #>FACE
        sta .fto+2
        lda #$34                ; the face for the loading picture comes with the title; it is kept in the RAM under the I/O chips
        sta $01
        ldx #0
        ldy #8
.fcopy  lda FACEP,x
.fto    sta FACE,x
        inx
        bne .fcopy
        inc .fcopy+2
        inc .fto+2
        dey
        bne .fcopy
        lda #$36
        sta $01
        lda #0
        sta h_on
        jsr tpic
        lda #0
        sta c_n
        lda #2
        sta $dd00
        lda #$78
        sta $d018
        lda #$7f
        sta $dc0d
        lda $dc0d
        jsr $9400               ; the tune comes with the picture, title/blues_ovl.asm
        lda #0
        sta $d020
        sta $d021
        jsr tshow
        ldx #1
        stx intitle
.frame  lda #226                ; the text is hires
-       cmp $d012
        bne -
        lda #$c8
        sta $d016
        lda #251
-       cmp $d012
        bne -
        lda h_mode
        sta $d016
        jsr $9403
        lda h_on
        bne +
        jsr candy
+       lda #$7f                ; space: how to play, and back
        sta $dc00
        lda $dc01
        ldy #255
        sty $dc00
        and #$10
        cmp h_key
        beq .nosp
        sta h_key
        cmp #0
        bne .nosp
        lda h_on
        eor #1
        sta h_on
        jsr tpic
        jsr tshow
.nosp
        lda $dc00
        and #$10
        bne .up
        lda intitle
        cmp #2
        bne .frame              ; fire must be let go of first
        lda #0
        sta intitle
        ldx #$18
-       sta $d400,x
        dex
        bpl -
        sta $d011
        rts
.up     lda #2
        sta intitle
        bne .frame
intitle !byte 0
h_on    !byte 0                 ; 1 = the page that tells how to play, tools/help.py
h_mode  !byte 0
h_key   !byte 0
HELPP   = $a700
; unpack the picture, title or help
tpic    lda #0
        sta $d011
        sta $d404
        sta $d40b
        sta $d412
        lda #>TITLEP
        ldy h_on
        beq +
        lda #>HELPP
+       sta u_src+1
        lda #0
        sta u_src
        sta u_dst
        lda #$58
        sta u_dst+1
        jsr unpack
        ldx #0
-       lda $5800,x
        sta $d800,x
        lda $5900,x
        sta $d900,x
        lda $5a00,x
        sta $da00,x
        lda $5b00,x
        sta $db00,x
        inx
        bne -
        lda #$c8                ; all of it hires
        ldy h_on
        bne +
        lda cheat
        beq ++
        jsr coward
++      lda #$d8
+       sta h_mode
        rts
tshow   lda h_mode
        sta $d016
        lda #251
-       cmp $d012
        bne -
        lda #$3b
        sta $d011
        rts
; the word CANDY on the title: lives without end
candy   ldx c_n
        cpx #5
        bne .kk
        rts                     ; .cr
.kk
        lda c_col,x
        sta $dc00
        lda $dc01
        and c_row,x
        ldy #255
        sty $dc00
        cmp #0
        bne .cr
        inc c_n
        cpx #4
        bne .cr
        inc cheat
coward  lda #<(TBMP+23*320+64)  ; two lines of 24 letters
        sta u_dst
        lda #>(TBMP+23*320+64)
        sta u_dst+1
        lda #0                  ; the rest of the line about SPACE
        ldx #7
-       sta TSCR+23*40,x
        sta TSCR+23*40+32,x
        dex
        bpl -
        ldx #0
.wl     stx .cx
        lda #0
        sta u_cp+1
        lda c_text,x
        asl
        asl
        asl
        rol u_cp+1
        adc #<lf
        sta u_cp
        lda u_cp+1
        adc #>lf
        sta u_cp+1
        ldy #7
-       lda (u_cp),y
        sta (u_dst),y
        dey
        bpl -
        lda #$10
        cpx #24
        bcs +
        lda #$70
        sta TSCR+23*40+8,x
        bne ++
+       sta TSCR+24*40+8-24,x
++      lda #8
        cpx #23
        bne +
        lda #128+8              ; to the next line
+       clc
        adc u_dst
        sta u_dst
        bcc +
        inc u_dst+1
+       ldx .cx
        inx
        cpx #48
        bne .wl
.cr     rts
.cx     !byte 0
TBMP    = $6000
TSCR    = $5c00
c_n     !byte 0
c_col   !byte $fb,$fd,$ef,$fb,$f7       ; C A N D Y: column and row of the keyboard
c_row   !byte $10,$04,$80,$04,$02

; ---------------------------------------------------------------- loading picture: Amigo's face, text, twelve bones that turn yellow
; bank 3: screen $cc00, bitmap $e000. a = group 1-3
LSCR    = $cc00
LBMP    = $e000
LTMP    = $7e00
BONEROW = 21
showload
        sei
        sta t_grp
        lda #0
        sta $d01a
        sta $d015
        sta $d011
        sta p_n
        sta p_acc
        tax
        ldy #$20                ; empty bitmap
        lda #>LBMP
        sta .clr+2
        txa
.clr    sta LBMP,x
        inx
        bne .clr
        inc .clr+2
        dey
        bne .clr
-       sta LSCR,x
        sta LSCR+$100,x
        sta LSCR+$200,x
        sta LSCR+$300,x
        sta $d800,x
        sta $d900,x
        sta $da00,x
        sta $db00,x
        inx
        bne -
        lda #<FACE
        sta u_src
        lda #>FACE
        sta u_src+1
        lda #<LTMP
        sta u_dst
        lda #>LTMP
        sta u_dst+1
        lda #$34
        sta $01
        jsr unpack
        lda #$36
        sta $01
        ; the face: 16 rows of 20 cells at column 10, row 1
        lda #<LTMP
        sta u_src
        lda #>LTMP
        sta u_src+1
        lda #<(LBMP+320+80)
        sta u_dst
        lda #>(LBMP+320+80)
        sta u_dst+1
        ldx #16
.fr     ldy #159
-       lda (u_src),y
        sta (u_dst),y
        dey
        cpy #255
        bne -
        clc
        lda u_src
        adc #160
        sta u_src
        bcc +
        inc u_src+1
+       clc
        lda u_dst
        adc #<320
        sta u_dst
        lda u_dst+1
        adc #>320
        sta u_dst+1
        dex
        bne .fr
        lda #<(LSCR+50)
        sta u_dst
        sta u_cp
        lda #>(LSCR+50)
        sta u_dst+1
        lda #>($d800+50)
        sta u_cp+1
        ldx #16
.fc     ldy #19
-       lda (u_src),y
        sta (u_dst),y
        dey
        bpl -
        inc u_src+1             ; the colours are 320 bytes further on
        tya
        clc
        adc #65                 ; y = 255: 64
        tay
-       lda (u_src),y
        sty .y
        pha
        tya
        sec
        sbc #64
        tay
        pla
        sta (u_cp),y
        ldy .y
        iny
        cpy #84
        bne -
        dec u_src+1
        clc
        lda u_src
        adc #20
        sta u_src
        bcc +
        inc u_src+1
+       clc
        lda u_dst
        adc #40
        sta u_dst
        sta u_cp
        bcc +
        inc u_dst+1
        inc u_cp+1
+       dex
        bne .fc
        ; the text, letters two cells wide, row 18
        lda #<(LBMP+18*320)
        sta u_dst
        lda #>(LBMP+18*320)
        sta u_dst+1
        ldx t_grp
        lda #<(t_text-20)
        sta .tx+1
        lda #>(t_text-20)
        sta .tx+2
-       clc
        lda .tx+1
        adc #20
        sta .tx+1
        bcc +
        inc .tx+2
+       dex
        bne -
        stx .ch
        lda #20
        sta .cnt
.lt     ldx .ch
.tx     lda t_text,x
        inc .ch
        ldx #0
        stx u_cp+1
        asl
        asl
        asl
        rol u_cp+1
        adc #<lf
        sta u_cp
        lda u_cp+1
        adc #>lf
        sta u_cp+1
        ldy #7
.ll     lda (u_cp),y
        pha
        lsr
        lsr
        lsr
        lsr
        tax
        lda wide,x
        sta (u_dst),y
        pla
        and #15
        tax
        tya
        ora #8
        tay
        lda wide,x
        sta (u_dst),y
        tya
        and #7
        tay
        dey
        bpl .ll
        clc
        lda u_dst
        adc #16
        sta u_dst
        bcc +
        inc u_dst+1
+       dec .cnt
        bne .lt
        ldx #39
        lda #$10
-       sta LSCR+18*40,x
        dex
        bpl -
        ; bones
        lda #<(LBMP+BONEROW*320+16)
        sta u_dst
        lda #>(LBMP+BONEROW*320+16)
        sta u_dst+1
        ldx #12
.bo     ldy #23
-       lda t_bone,y
        sta (u_dst),y
        dey
        bpl -
        clc
        lda u_dst
        adc #24
        sta u_dst
        bcc +
        inc u_dst+1
+       dex
        bne .bo
        ldx #35
        lda #$e0
-       sta LSCR+BONEROW*40+2,x
        dex
        bpl -
        ldx t_grp
        lda t_add-1,x
        sta p_add
        lda #0                  ; bank 3
        sta $dd00
        lda #$38
        sta $d018
        lda #6
        sta $d020
        sta $d021
        lda #$d8
        sta $d016
        lda #$3b
        sta $d011
        rts
.y      !byte 0
.ch     !byte 0
.cnt    !byte 0
t_grp   !byte 0
p_n     !byte 12                ; bones that are yellow, 12 = no picture up
p_acc   !byte 0
p_add   !byte 0
; called by the loader once per sector
fl_tick lda p_n
        cmp #12
        bcs +
        lda p_acc
        clc
        adc p_add
        sta p_acc
        bcc +
        lda p_n
        asl
        adc p_n
        tax
        lda #$70
        sta LSCR+BONEROW*40+2,x
        sta LSCR+BONEROW*40+3,x
        sta LSCR+BONEROW*40+4,x
        inc p_n
+       rts
wide    !byte $00,$01,$04,$05,$10,$11,$14,$15,$40,$41,$44,$45,$50,$51,$54,$55
        !source "build/loading.inc"
