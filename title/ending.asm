; the ending, loaded at $8000 after the last level: Amigo asleep by the stove, Pixel Breeze, points, best score with a name
; picture: colours $5800, screen $5c00, bitmap $6000. The score is still in the game's screen, the letters in its char set
        !to "build/endcode.bin", plain
        !source "build/mainlab.inc"     ; unpack u_src u_dst SCREEN DIGIT0
CHARS   = $4000
BMP     = $6000
SCR     = $5c00
FR      = 7                     ; the fire: 5 x 5 cells from row 7, column 7
FC      = 7
BEST    = $0340                 ; stays between games: "AQ", 6 digits, 8 letters
NAMEC   = 28                    ; column of the name
e_ptr   = $61                   ; 2
e_dst   = $63                   ; 2
e_tmp   = $65
e_fire  = $30                   ; picture of the fire
e_ft    = $31
e_glit  = $32
e_clk   = $33
e_state = $34                   ; 0 writes the name, 1 waits for fire
e_cur   = $35                   ; which letter
e_joy   = $36
e_old   = $37
e_rep   = $38
e_wait  = $39                   ; frames before fire counts
        * = $8000
        sei
        lda #0
        sta $d01a
        sta $d015
        sta $d011
        sta $d020
        sta $d021
        lda #$7f
        sta $dc0d
        lda $dc0d
        lda #<pic
        sta u_src
        lda #>pic
        sta u_src+1
        lda #<$5800
        sta u_dst
        lda #>$5800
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
        stx e_fire
        stx e_glit
        stx e_clk
        stx e_cur
        stx e_joy
        stx e_rep
        stx $c6                 ; no old keys
        lda #64
        sta $c5
        lda #6
        sta e_ft
        lda #60
        sta e_wait
        lda BEST                ; the first time: somebody to beat
        cmp #1
        bne .fresh
        lda BEST+1
        cmp #17
        beq .cmp
.fresh  ldx #15
-       lda first,x
        sta BEST,x
        dex
        bpl -
.cmp    lda #1
        sta e_state
        ldx #0
-       lda SCREEN+14,x
        cmp BEST+2,x
        bcc .show               ; lower
        bne .new
        inx
        cpx #6
        bne -
        beq .show               ; the same: the old one stays
.new    ldx #5
-       lda SCREEN+14,x
        sta BEST+2,x
        dex
        bpl -
        ldx #7
        lda #0
        sta e_state
-       sta BEST+8,x
        dex
        bpl -
.show   lda #<t_score
        ldx #>t_score
        ldy #22
        jsr line
        ldx #5
-       lda SCREEN+14,x
        sta e_tmp
        txa
        pha
        clc
        adc #7
        jsr put22
        pla
        pha
        tax
        lda BEST+2,x
        sta e_tmp
        txa
        clc
        adc #21
        jsr put22
        pla
        tax
        dex
        bpl -
        jsr name
        ldx #3                  ; how many bonus levels
        ldy #DIGIT0
-       lda bfound,x
        beq +
        iny
+       dex
        bpl -
        sty t_found+T_FN
        cpy #DIGIT0+4
        bne +
        lda #<t_fall
        sta t_help+4
        lda #>t_fall
        sta t_help+5
+       jsr help
        jsr breeze_init
        lda #251
-       cmp $d012
        bne -
        lda #2
        sta $dd00
        lda #$78
        sta $d018
        lda #$d8
        sta $d016
        lda #$3b
        sta $d011
frame   lda #227                ; the text is hires (the top line of the letters is empty)
-       cmp $d012
        bne -
        lda #$c8
        sta $d016
        lda #251
-       cmp $d012
        bne -
        lda #$d8
        sta $d016
        jsr breeze
        jsr fire
        inc e_clk
        jsr glitter
        jsr $ff9f               ; keyboard
        lda $dc00
        eor #$1f
        and #$1f
        ldx e_joy
        stx e_old
        sta e_joy
        lda e_wait
        beq +
        dec e_wait
+       lda e_state
        beq .write
        lda e_wait              ; press fire to start again
        bne frame
        lda e_old
        eor #$ff
        and e_joy
        and #$10
        beq frame
        ldx #$18
        lda #0
-       sta $d400,x
        dex
        bpl -
        sta $d011
        rts
.write  jsr write
        jmp frame

; ---------------------------------------------------------------- the name
write   lda $c6                 ; a key?
        beq .joy
        lda #0
        sta $c6
        lda $0277
        and #$7f
        cmp #13
        bne +
        jmp .done
+       cmp #20
        bne +
        jmp .del
+
        ldx #N_KEYS-1
-       cmp k_pet,x
        beq .key
        dex
        bpl -
        cmp #$30
        bcc .joy
        cmp #$3a
        bcc .digit
        cmp #$41
        bcc .joy
        cmp #$5b
        bcs .joy
        sbc #$3f                ; carry clear: minus 64
        bne .type
.digit  sbc #$30-DIGIT0-1
        bne .type
.key    lda k_chr,x
.type   ldx e_cur
        sta BEST+8,x
        jsr .right
        jmp name
.joy    lda e_old
        eor #$ff
        and e_joy
        tay                     ; y = just pressed
        and #$10
        beq +
        lda e_wait
        beq .done
+       tya
        and #8
        bne .right
        tya
        and #4
        bne .left
        lda e_joy
        and #3
        bne +
        sta e_rep
        rts
+       ldx e_rep               ; up and down: at once, then after a while faster
        inc e_rep
        cpx #0
        beq +
        cpx #18
        bcc .r
        ldx #13
        stx e_rep
+       ldx e_cur
        lsr
        lda BEST+8,x
        bcc .dn
        adc #0                  ; up: the next letter
        cmp #DIGIT0+10
        bcc .set
        lda #0
        beq .set
.dn     sec
        sbc #1
        bcs .set
        lda #DIGIT0+9
.set    cmp #DIGIT0+10
        bcc +
        lda #0
+       sta BEST+8,x
        jmp name
.right  ldx e_cur
        cpx #7
        bcs .r
        inc e_cur
        jmp name
.del    ldx e_cur               ; delete: this letter, or the one before when it is empty
        lda BEST+8,x
        bne +
        txa
        beq .r
        dec e_cur
        dex
+       lda #0
        sta BEST+8,x
        jmp name
.left   lda e_cur
        beq .r
        dec e_cur
        jmp name
.r      rts
.done   ldx #7                  ; no name: it was Amigo
-       lda BEST+8,x
        bne +
        dex
        bpl -
        ldx #7
-       lda first+8,x
        sta BEST+8,x
        dex
        bpl -
+       lda #1
        sta e_state
        lda #30
        sta e_wait
        jsr name
help    lda e_state
        eor #1
        asl
        tay
        lda t_help,y
        ldx t_help+1,y
        pha
        txa
        pha
        lda t_help+4,y
        ldx t_help+5,y
        ldy #23
        jsr line
        pla
        tax
        pla
        ldy #24
        jmp line
name    ldx #7
-       txa
        pha
        lda BEST+8,x
        bne +
        ldy e_state             ; an empty place while it is written
        bne +
        cpx e_cur
        bne +
        lda #42                 ; -
+       sta e_tmp
        txa
        clc
        adc #NAMEC
        jsr put22
        pla
        tax
        dex
        bpl -
        rts

; a glint runs through the name, the letter that is written blinks
glitter lda e_clk
        and #3
        bne +
        inc e_glit
+       ldx #7
-       txa
        clc
        adc e_glit
        and #15
        tay
        lda glint,y
        ldy e_state
        bne +
        cpx e_cur
        bne +
        lda e_clk
        and #16
        beq ++
        lda #$b0
        bne +
++      lda #$10
+       sta SCR+22*40+NAMEC,x
        dex
        bpl -
        rts
glint   !byte $70,$70,$80,$80,$a0,$80,$70,$10,$10,$70,$80,$a0,$80,$70,$10,$70

; ---------------------------------------------------------------- e_tmp = char to row 22, column a
put22   ldy #22
putc    sty .row                ; char e_tmp at column a, row y
        ldx #0
        stx e_dst+1
        asl
        asl
        asl
        rol e_dst+1
        adc rowl-22,y
        sta e_dst
        lda e_dst+1
        adc rowh-22,y
        sta e_dst+1
        lda #0
        sta e_ptr+1
        lda e_tmp
        asl
        asl
        asl
        rol e_ptr+1
        sta e_ptr
        lda e_ptr+1
        ora #>CHARS
        sta e_ptr+1
        ldy #7
-       lda (e_ptr),y
        sta (e_dst),y
        dey
        bpl -
        ldy .row
        rts
.row    !byte 0
rowl    !byte <(BMP+22*320),<(BMP+23*320),<(BMP+24*320)
rowh    !byte >(BMP+22*320),>(BMP+23*320),>(BMP+24*320)
line    sta .l+1                ; 40 chars from a/x to row y
        stx .l+2
        ldx #39
.l      lda $ffff,x
        sta e_tmp
        txa
        pha
        jsr putc
        pla
        tax
        dex
        bpl .l
        rts

; ---------------------------------------------------------------- the fire: eight pictures, and its light on the floor
fire    dec e_ft
        bne .fr
        lda #6
        sta e_ft
        ldx e_fire
        inx
        txa
        and #7
        sta e_fire
        tax
        lda f_lo,x
        sta e_ptr
        lda f_hi,x
        sta e_ptr+1
        ldy #199
        !for .i, 4, 0 {
-       lda (e_ptr),y
        sta BMP+(FR+.i)*320+FC*8-.i*40,y
        dey
        !if .i > 0 {
        cpy #.i*40
        bcs -
        } else {
        cpy #255
        bne -
        }
        }
        lda g_lo,x
        sta e_ptr
        lda g_hi,x
        sta e_ptr+1
        ldy #N_GLOW-1
-       lda (e_ptr),y
        ldx g_pos,y
        sta $d800+17*40,x
        dey
        bpl -
.fr     rts
f_lo    !for .i, 0, 7 { !byte <(flames+.i*200) }
f_hi    !for .i, 0, 7 { !byte >(flames+.i*200) }
g_lo    !for .i, 0, 7 { !byte <(glows+.i*N_GLOW) }
g_hi    !for .i, 0, 7 { !byte >(glows+.i*N_GLOW) }
flames  !bin "title/end_fire.bin"
        !source "build/ending.inc"      ; texts, N_GLOW, g_pos, glows
        !zone z_breeze {
        !source "src/breeze.asm"
        }
pic     !bin "build/endpic.bin"
        !if * > $c800 { !error "too long" }
