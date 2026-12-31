; the ending, loaded at $8000 after the last level: Amigo asleep by the stove, Pixel Breeze, points, best score with a name
; With OVER: the end of a game that was lost: a churchyard, a skeleton that dances (tools/skeleton.py), Danse macabre (tools/danse.py)
; picture: colours $5800, screen $5c00, bitmap $6000. The score is still in the game's screen, the letters in its char set
        !ifdef OVER {
        !to "build/overcode.bin", plain
        } else {
        !to "build/endcode.bin", plain
        }
        !source "build/mainlab.inc"     ; unpack u_src u_dst SCREEN DIGIT0
CHARS   = $4000
BMP     = $6000
SCR     = $5c00
FR      = 7                     ; the fire: 5 x 5 cells from row 7, column 7
FC      = 7
NAMEC   = 28                    ; column of the name
e_ptr   = $61                   ; 2
e_dst   = $63                   ; 2
e_tmp   = $65
        !ifdef OVER {
E0      = $20                   ; the player of the tune has $34-$3f
        } else {
E0      = $30
        }
e_fire  = E0                    ; picture of the fire
e_ft    = E0+1
e_glit  = E0+2
e_clk   = E0+3
e_state = E0+4                  ; 0 writes the name, 1 waits for fire
e_cur   = E0+5                  ; which letter
e_joy   = E0+6
e_old   = E0+7
e_rep   = E0+8
e_wait  = E0+9                  ; frames before fire counts
e_row   = E0+10                 ; which place in the list, 0-4
level   = $4d
N_BEST  = 5
B_LEN   = 14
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
        jsr hs_ok
        beq +
        jsr hs_new
+       lda #1
        sta e_state
        ldy #0                  ; his place: the first one he has beaten
        sty e_row
.rank   ldx #0
-       lda SCREEN+14,x
        cmp BEST+2,y
        bcc .next               ; lower
        bne .new
        iny
        inx
        cpx #6
        bne -
.next   inc e_row               ; the same: the old one stays
        ldx e_row
        ldy times,x
        cpx #N_BEST
        bne .rank
        lda #0                  ; not on the list: the best one is shown
        sta e_row
        beq +
.new    lda #0
        sta e_state
+       ldx e_row
        ldy times,x
        ldx #0
-       lda BEST+2,y
        sta cur+2,x
        iny
        inx
        cpx #B_LEN
        bne -
        lda e_state
        bne .show
        ldx #5
-       lda SCREEN+14,x
        sta cur+2,x
        dex
        bpl -
        ldx #7
        lda #0
-       sta cur+8,x
        dex
        bpl -
        ldx e_row               ; place 2 to 5
        beq .show
        txa
        clc
        adc #DIGIT0+1
        sta t_score+T_BEST+3
        ldx #2
-       lda t_no,x
        sta t_score+T_BEST,x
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
        lda cur+2,x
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
        !ifdef OVER {
        lda level
        ldx #DIGIT0
-       cmp #10
        bcc +
        sbc #10
        inx
        bne -
+       ora #0
        clc
        adc #DIGIT0
        sta t_found+T_FN+1
        stx t_found+T_FN
        cpx #DIGIT0
        bne +
        lda #0                  ; no 0 in front
        sta t_found+T_FN
        } else {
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
        }
+       jsr help
        !ifdef OVER {
        jsr o_init
        } else {
        jsr breeze_init
        }
        lda #251
-       cmp $d012
        bne -
        lda #2
        sta $dd00
        lda #$78
        sta $d018
        !ifdef OVER {
        lda #$c8
        } else {
        lda #$d8
        }
        sta $d016
        lda #$3b
        sta $d011
        !ifdef OVER {
frame   lda #212                ; below his feet
-       cmp $d012
        bne -
        jsr o_frame
        } else {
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
        }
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
        sta cur+8,x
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
        lda cur+8,x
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
+       sta cur+8,x
        jmp name
.right  ldx e_cur
        cpx #7
        bcs .r
        inc e_cur
        jmp name
.del    ldx e_cur               ; delete: this letter, or the one before when it is empty
        lda cur+8,x
        bne +
        txa
        beq .r
        dec e_cur
        dex
+       lda #0
        sta cur+8,x
        jmp name
.left   lda e_cur
        beq .r
        dec e_cur
        jmp name
.r      rts
.done   ldx #7                  ; no name: it was Amigo
-       lda cur+8,x
        bne +
        dex
        bpl -
        ldx #7
-       lda first+8,x
        sta cur+8,x
        dex
        bpl -
+       lda #1
        sta e_state
        jsr name
        jsr insert
        jsr save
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
        lda cur+8,x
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

; ---------------------------------------------------------------- into the list, and the list to the disk
insert  ldx e_row               ; the ones below move down
        ldy times,x
        sty e_tmp
        ldx #(N_BEST-1)*B_LEN
-       cpx e_tmp
        beq +
        dex
        lda BEST+2,x
        sta BEST+2+B_LEN,x
        jmp -
+       ldy #0
-       lda cur+2,y
        sta BEST+2,x
        inx
        iny
        cpy #B_LEN
        bne -
        rts
save    lda #<t_save
        ldx #>t_save
        ldy #23
        jsr line
        lda #<t_empty
        ldx #>t_empty
        ldy #24
        jsr line
        ldx #$18                ; the drive takes a few seconds: quiet
        lda #0
-       sta $d400,x
        dex
        bpl -
        sta $9d                 ; no messages from the KERNAL
        lda #$ff                ; nobody presses STOP
        sta $91
        lda $ba
        jsr $ffb1               ; the old one goes: S0:HI on the command channel
        lda #$6f
        jsr $ff93
        ldx #0
-       lda t_scr,x
        jsr $ffa8
        inx
        cpx #5
        bne -
        jsr $ffae
        lda #1
        ldx $ba
        ldy #1
        jsr $ffba
        lda #2
        ldx #<(t_scr+3)
        ldy #>(t_scr+3)
        jsr $ffbd
        lda #<BEST
        sta e_ptr
        lda #>BEST
        sta e_ptr+1
        lda #e_ptr
        ldx #<(BEST+2+N_BEST*B_LEN)
        ldy #>(BEST+2+N_BEST*B_LEN)
        jsr $ffd8
        jsr $ffcc
        lda #0                  ; what the drive says, so that its lamp stops blinking when the disk is write protected
        sta $90
        lda $ba
        jsr $ffb4
        lda #$6f
        jsr $ff96
        ldx #60
-       jsr $ffa5
        lda $90
        bne +
        dex
        bne -
+       jsr $ffab
        sei
        lda #$7f
        sta $dc0d
        lda $dc0d
        lda #$0f
        sta $d418
        lda #0
        sta $c6
        rts
t_scr   !pet "s0:hi"
times   !for .i, 0, N_BEST { !byte .i*B_LEN }
cur     !fill 16,0
        !source "title/hsfile.asm"
        !source "build/hiscore.inc"

        !ifdef OVER {
; ---------------------------------------------------------------- the skeleton
SK      = $a600                 ; eight frames of 14 rows of 12 cells
SKN     = 1344
SKX     = 14                    ; cells
SKY     = 6
o_t     = E0+11                 ; frames left of the step
o_n     = E0+12                 ; place in the dance
o_new   = E0+13
o_init  lda #<skel
        sta u_src
        lda #>skel
        sta u_src+1
        lda #<SK
        sta u_dst
        lda #>SK
        sta u_dst+1
        jsr unpack
        lda #<SK                ; the four others are the same in a mirror: cell 11 - c, bits turned round
        sta u_src
        lda #>SK
        sta u_src+1
        lda #<(SK+4*SKN)
        sta u_dst
        lda #>(SK+4*SKN)
        sta u_dst+1
        lda #4*14
        sta e_tmp
.srow    ldy #95
-       lda (u_src),y
        ldx #8
.bit    lsr
        rol .b
        dex
        bne .bit
        sty .sy
        tya                     ; the cell from the other end
        and #$78
        eor #$ff
        sec
        adc #88
        sta .t
        tya
        and #7
        clc
        adc .t
        tay
        lda .b
        sta (u_dst),y
        ldy .sy
        dey
        bpl -
        clc
        lda u_src
        adc #96
        sta u_src
        bcc +
        inc u_src+1
+       clc
        lda u_dst
        adc #96
        sta u_dst
        bcc +
        inc u_dst+1
+       dec e_tmp
        bne .srow
        lda #15
        sta $d418
        lda #0
        sta o_n
        sta $d417
        lda #1
        sta o_t
        jmp tr_init
.b      !byte 0
.sy      !byte 0
.t      !byte 0

t_tempo !byte 8                 ; frames of an eighth
o_frame jsr tr_play
        dec o_t
        beq +
        rts
+       lda #16                 ; a step on every quarter
        sta o_t
        ldx o_n
        inx
        cpx #N_DANCE
        bcc +
        ldx #0
+       stx o_n
        ldy dance,x
        lda sk_lo,y
        sta e_ptr
        lda sk_hi,y
        sta e_ptr+1
        ldx #0                  ; where the 14 rows are
-       lda e_ptr
        ldy at_op,x
        sta .cp+1,y
        lda e_ptr+1
        sta .cp+2,y
        clc
        lda e_ptr
        adc #96
        sta e_ptr
        bcc +
        inc e_ptr+1
+       inx
        cpx #14
        bne -
        ldy #95
.cp
        !for .i, 0, 6 {
        lda SK,y
        sta BMP+(SKY+.i)*320+SKX*8,y
        }
        dey
        bmi +
        jmp .cp
+       ldy #95
.cp2
        !for .i, 7, 13 {
        lda SK,y
        sta BMP+(SKY+.i)*320+SKX*8,y
        }
        dey
        bmi +
        jmp .cp2
+       rts
at_op   !for .i, 0, 6 { !byte .i*6 }
        !for .i, 7, 13 { !byte .cp2-.cp+(.i-7)*6 }
sk_lo   !for .i, 0, 7 { !byte <(SK+.i*SKN) }
sk_hi   !for .i, 0, 7 { !byte >(SK+.i*SKN) }
; 0 arms up, 1 kicks, 2 a hand on the hip, 3 arms out; +4 = mirrored. Three steps in a bar
dance   !byte 0,1,0, 0,5,0, 0,1,0, 0,5,0, 2,3,2, 6,7,6, 2,3,2, 6,7,6
        !byte 1,3,2, 5,7,6, 1,3,2, 5,7,6, 0,3,7, 0,7,3, 1,5,1, 5,1,5
N_DANCE = *-dance
skel    !bin "build/skel.bin"
TR_INS  = 1
        !zone z_tracks {
        !source "src/tracks.asm"
        }
        !source "build/tune_danse.inc"
        !source "build/over.inc"
pic     !bin "build/overpic.bin"
        !if * > SK { !error "too long" }
        } else {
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
        }
