; the list of the best scores, on H at the title. Loaded at $ae00 with the title picture, behind the page that tells how to play. title/blues_ovl.asm calls it
        !to "build/hiscore.bin", plain
        !source "build/mainlab.inc"
BMP     = $6000
SCR     = $5c00
N_BEST  = 5
B_LEN   = 14
        * = $ae00
        jmp first
        ; once a frame: the tune, the key
        jsr $9406
        lda h_on
        bne +
        sta hs_on               ; SPACE has taken it away
+       lda #$f7                ; H
        sta $dc00
        lda $dc01
        ldy #255
        sty $dc00
        and #$20
        cmp hs_key
        beq .rts
        sta hs_key
        cmp #0
        bne .rts
        lda hs_on
        beq show
        lda #0                  ; back
        sta hs_on
        sta h_on
        jsr tpic
        jmp tshow
.rts    rts
hs_on   !byte 0
hs_key  !byte $20

; the title for the first time: the list from the disk
first   jsr hs_ok
        beq .tune
        lda hs_name
        sta fl_name
        lda hs_name+1
        sta fl_name+1
        jsr fl_load
        bcc +
        lda #1                  ; another drive
        ldx $ba
        ldy #1
        jsr $ffba
        lda #2
        ldx #<hs_name
        ldy #>hs_name
        jsr $ffbd
        lda #0
        jsr $ffd5
+       sei
        lda #2
        sta $dd00
        jsr hs_ok
        beq .tune
        jsr hs_new
.tune   jmp $9409
hs_name !pet "hi"

show    lda #1
        sta hs_on
        sta h_on
        ldx #0
        stx $d011
        stx $d404
        stx $d40b
        stx $d412
        lda #>BMP
        sta .c+2
        ldy #$20
        txa
.c      sta BMP,x
        inx
        bne .c
        inc .c+2
        dey
        bne .c
-       lda #$16                ; white on blue
        sta SCR,x
        sta SCR+$100,x
        sta SCR+$200,x
        sta SCR+$2e8,x
        inx
        bne -
        lda #$c8
        sta h_mode
        lda #<hs_page           ; row, column, colour, chars, 255. 254 = the end
        sta u_src
        lda #>hs_page
        sta u_src+1
.line   jsr .get
        cmp #254
        beq .list
        sta hrow
        jsr .get
        sta hcol
        jsr .get
        sta hink
-       jsr .get
        cmp #255
        beq .line
        jsr hchar
        jmp -
.list   ldx #0                  ; the five
        stx .n
        lda #7
        sta hrow
.ent    ldx .n
        lda inks,x
        sta hink
        lda #6
        sta hcol
        txa
        clc
        adc #DIGIT0+1
        jsr hchar
        ldx .n
        lda at,x
        clc
        adc #6
        sta .hi
        ldx #8
        lda #11
        jsr .word
        ldx .n
        lda at,x
        sta .hi
        ldx #6
        lda #27
        jsr .word
        lda hrow
        clc
        adc #3
        sta hrow
        inc .n
        lda .n
        cmp #N_BEST
        bne .ent
        jmp tshow
.word   sta hcol
        stx .m
-       ldx .hi
        lda BEST+2,x
        jsr hchar
        inc .hi
        dec .m
        bne -
        rts
.get    ldy #0
        lda (u_src),y
        inc u_src
        bne +
        inc u_src+1
+       rts
.n      !byte 0
.hi     !byte 0
.m      !byte 0
inks    !byte $76,$76,$16,$16,$16
at      !for .i, 0, N_BEST-1 { !byte .i*B_LEN }
hrow    !byte 0
hcol    !byte 0
hink    !byte 0
; char a at hrow, hcol, colour hink; one step to the right
hchar   ldy #0
        sty u_cp+1
        asl
        asl
        asl
        rol u_cp+1
        clc
        adc #<hfont
        sta u_cp
        lda u_cp+1
        adc #>hfont
        sta u_cp+1
        ldx hrow
        lda rlo,x               ; the row in the screen
        clc
        adc hcol
        sta u_dst
        lda rhi,x
        adc #0
        sta u_dst+1
        lda hink
        sta (u_dst),y
        lda u_dst+1             ; in the bitmap: eight times as far from the start
        sec
        sbc #>SCR
        asl u_dst
        rol
        asl u_dst
        rol
        asl u_dst
        rol
        clc
        adc #>BMP
        sta u_dst+1
        ldy #7
-       lda (u_cp),y
        sta (u_dst),y
        dey
        bpl -
        inc hcol
        rts
rlo     !for .i, 0, 24 { !byte <(SCR+.i*40) }
rhi     !for .i, 0, 24 { !byte >(SCR+.i*40) }
        !source "title/hsfile.asm"
        !source "build/hiscore.inc"     ; hs_def
        !source "build/hspage.inc"      ; hfont, hs_page
        !if * > $bf00 { !error "too long" }
