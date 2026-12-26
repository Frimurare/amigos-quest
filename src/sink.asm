; ---------------------------------------------------------------- the kitchen sink, once per frame
; phase 0 dry, 1 the tap runs, 2 full, 3 the plug is out, 4 empty again, 5 the drain is open
SURF0   = 184                   ; picture line of the water: bottom, top
SURF1   = 74
RIM     = 8*40+27               ; where the jet crosses the far edge
sinkinit
        lda lv_kind
        cmp #1
        bne .sr
        lda #0
        sta phase
        sta lv_water
        lda #SURF0
        sta surf
        lda #SURF0+49
        sta lv_split
.dryjet lda SCREEN+RIM+1        ; no water from the tap
        sta SCREEN+RIM
        lda COLSRC+RIM+1
        sta $d800+RIM
        jsr ringptr
        lda #0
        ldy #15
-       sta (ptr),y
        dey
        bpl -
.sr     rts
ringptr lda lv_ring             ; ptr = the first moving char
        sta ptr
        lda #0
        ldx #3
-       asl ptr
        rol
        dex
        bne -
        adc #>CHARS
        sta ptr+1
        rts

sink    lda lv_kind
        cmp #1
        bne .sr
        lda phase
        beq .sr
        cmp #2
        beq .afloat
        bcs .out
        lda lv_ring
        sta SCREEN+RIM
        lda #9
        sta $d800+RIM
        jsr ringptr               ; the jet falls two lines a frame
        lda clock
        asl
        eor #15
        and #15
        tax
        ldy #0
-       lda jet,x
        sta (ptr),y
        inx
        txa
        and #15
        tax
        iny
        cpy #16
        bne -
        jsr .rush
        lda clock
        lsr
        bcs .afloat
        dec surf
        jsr .level
        lda surf
        cmp #156                ; over its ears
        bne +
        lda #255
        sta mgone
        sta mgone+1
        lda #1                  ; 1000 points
        ldy #2
        jsr score
        lda #4
        jsr startsfx
        jsr found
        jsr found
+       lda surf
        cmp #SURF1
        bne .afloat
        inc phase
        jsr .dryjet
.afloat ldx #1                  ; the rat floats up, on its back
-       lda mgone,x
        cmp #2
        bcc +
        lda surf
        sec
        sbc #12
        cmp my,x
        bcc +
        sta my,x
+       dex
        bpl -
        rts
.out    cmp #4
        beq .empty
        bcs .done
        jsr .rush
        lda clock
        lsr
        bcs .afloat
        inc surf
        jsr .level
        lda surf
        cmp #SURF0
        bne .afloat
        inc phase
        lda #0
        sta lv_water
        sta swim
.done   rts
.empty  lda left
        bne .done
        inc phase
        jsr swapexit
        lda #3
        jmp startsfx
.rush   lda clock               ; the sound of water
        and #31
        bne .done
        lda #7
        jmp startsfx
.level  lda surf
        clc
        adc #49
        sta lv_split
        sec
        sbc #59
        sta lv_water
        rts
phase   !byte 0
surf    !byte 0
jet     !byte $fc,$f3,$ff,$3f,$f3,$fc,$cf,$ff,$3f,$fc,$ff,$cf,$f3,$ff,$fc,$3f
