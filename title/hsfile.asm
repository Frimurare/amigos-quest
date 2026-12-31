; ---------------------------------------------------------------- the best scores: five times 6 digits (chars of the game), 8 letters. At $0340, on the disk as "hi"
BEST    = $0340                 ; stays between games: "AQ", then the five
hs_ok   lda BEST                ; z = there is a list
        cmp #1
        bne +
        lda BEST+1
        cmp #17
+       rts
hs_new  ldx #N_BEST*B_LEN+1     ; somebody to beat
-       lda hs_def,x
        sta BEST,x
        dex
        bpl -
        rts
