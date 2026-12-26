; =====================================================================
;  2-bit fast loader for the 1541 (and the Ultimate's 1541 emulation).
;  Used by the intro (loads "GAME") and by the game (stage files).
;
;  fl_load:  fl_name  = first two letters of the file (PETSCII)
;            fl_over  = 0: load to the address in the file, else to fl_dest
;            out: carry set = not possible (wrong drive type, file or read
;            error). The caller then falls back to the KERNAL LOAD.
;  Raster IRQ and sprites must be off. The screen may stay on.
;
;  Protocol, per byte: drive releases CLK = ready. The C64 pulls DATA as
;  "go", releases it, and both sides then move four bit pairs on CLK/DATA
;  with fixed timing, 12 cycles per pair.
; =====================================================================
FL_PTR  = $fb                   ; 2 bytes, unused by both programs while loading
FL_DRV  = $0500                 ; drive code address (drive buffers 2-4)

fl_name: !pet "ga"
fl_over: !byte 0
fl_dest: !word 0
fl_cnt:  !byte 0
fl_first:!byte 0

fl_load:
        sei
        lda $ba
        bne +
        lda #8
        sta $ba
+       lda #$03                ; all serial lines released
        sta $dd00
        jsr fl_upload
        bcc +
        jmp fl_fail
+       sei
        ; the drive code pulls CLK while it works: no CLK = no drive code
        ldx #0
        ldy #0
-       bit $dd00
        bvc fl_started
        dex
        bne -
        dey
        bne -
        jmp fl_fail
fl_started:
        lda #1
        sta fl_first
fl_sector:
        lda $d020               ; flicker the border: "yes, it is loading"
        eor #$06
        sta $d020
        jsr fl_byte
        cmp #0
        beq fl_done
        cmp #$ff
        beq fl_fail
        sta fl_cnt
        lda fl_first
        beq fl_data
        ; the first two bytes of the file are its load address
        lda #0
        sta fl_first
        jsr fl_byte
        sta FL_PTR
        jsr fl_byte
        sta FL_PTR+1
        dec fl_cnt
        dec fl_cnt
        lda fl_over
        beq +
        lda fl_dest
        sta FL_PTR
        lda fl_dest+1
        sta FL_PTR+1
+       lda fl_cnt
        beq fl_sector
fl_data:
        jsr fl_byte
        ldy #0
        sta (FL_PTR),y
        inc FL_PTR
        bne +
        inc FL_PTR+1
+       dec fl_cnt
        bne fl_data
        jmp fl_sector
fl_done:
        lda #0
        sta $d020
        clc
        cli
        rts
fl_fail:
        lda #0
        sta $d020
        lda #$03
        sta $dd00
        sec
        cli
        rts

; receive one byte (clobbers X, Y)
fl_byte:
-       bit $dd00               ; wait until the drive releases CLK
        bvc -
        ldy #$23
        ldx #$03
-       lda $d012               ; do not let a badline stretch the transfer:
        and #7                  ; start only on lines x0 or x4..x7
        beq +
        cmp #4
        bcc -
+       sty $dd00               ; go (DATA low)
        nop
        nop
        stx $dd00               ; release at +8
        nop
        nop
        nop
        nop
        nop
        nop
        lda $dd00               ; +24
        lsr
        lsr
        nop
        nop
        eor $dd00               ; +36
        lsr
        lsr
        nop
        nop
        eor $dd00               ; +48
        lsr
        lsr
        nop
        nop
        eor $dd00               ; +60
        eor #$03
        nop
        nop
        nop
        rts

; ---------------- send the drive code with M-W, start it with M-E ----------------
fl_upload:
        lda #0
        sta $90
        lda #<fl_drvimage
        sta FL_PTR
        lda #>fl_drvimage
        sta FL_PTR+1
        lda #<FL_DRV
        sta fl_mw+3
        lda #>FL_DRV
        sta fl_mw+4
        lda fl_name
        sta fl_drvimage+(drv_name-FL_DRV)
        lda fl_name+1
        sta fl_drvimage+(drv_name-FL_DRV)+1
        lda #(fl_drvend-fl_drvimage+31)/32
        sta fl_cnt
fl_chunk:
        jsr fl_listen
        bcs fl_uperr
        ldx #0
-       lda fl_mw,x
        jsr $ffa8               ; CIOUT
        inx
        cpx #6
        bne -
        ldy #0
-       lda (FL_PTR),y
        jsr $ffa8
        iny
        cpy #32
        bne -
        jsr $ffae               ; UNLSN
        lda FL_PTR
        clc
        adc #32
        sta FL_PTR
        bcc +
        inc FL_PTR+1
+       lda fl_mw+3
        clc
        adc #32
        sta fl_mw+3
        bcc +
        inc fl_mw+4
+       dec fl_cnt
        bne fl_chunk
        jsr fl_listen
        bcs fl_uperr
        ldx #0
-       lda fl_me,x
        jsr $ffa8
        inx
        cpx #5
        bne -
        jsr $ffae               ; the drive starts when it is unlistened
        clc
        rts
fl_uperr:
        sec
        rts
fl_listen:
        lda $ba
        jsr $ffb1               ; LISTEN
        lda #$6f
        jsr $ff93               ; SECOND (command channel)
        lda $90
        bmi fl_uperr            ; device not present
        clc
        rts

fl_mw:  !pet "m-w"
        !byte 0,0,32
fl_me:  !pet "m-e"
        !byte <FL_DRV, >FL_DRV

; =====================================================================
;  drive side (runs in the 1541)
; =====================================================================
fl_drvimage:
!pseudopc FL_DRV {
drv_start:
        sei
        lda #$08                ; CLK low: "working"
        sta $1800
        cli                     ; the job loop needs the drive's irq
        lda #18
        sta drv_t
        lda #1
        sta drv_s
drv_dir:
        jsr drv_read
        bcc +
drv_nofile:
        jmp drv_err
+       ldx #0
drv_ent:
        lda $0302,x             ; file type, 0 = empty slot
        beq drv_next
        lda $0305,x
        cmp drv_name
        bne drv_next
        lda $0306,x
        cmp drv_name+1
        beq drv_found
drv_next:
        txa
        clc
        adc #$20
        tax
        bcc drv_ent
        lda $0300
        beq drv_nofile          ; end of the directory
        sta drv_t
        lda $0301
        sta drv_s
        jmp drv_dir
drv_found:
        lda $0303,x
        sta drv_t
        lda $0304,x
        sta drv_s
drv_file:
        ; two buffers: the next sector is read while this one is sent
        lda #0
        sta drv_b
        jsr drv_job             ; first sector into buffer 0
        jsr drv_wait
        bcs drv_err
drv_loop:
        lda drv_b
        clc
        adc #3                  ; buffer 0 = $0300, buffer 1 = $0400
        sta drv_g0+2
        sta drv_g1+2
        sta drv_g2+2
        sta drv_g3+2
drv_g0: lda $0300               ; link track
        sta drv_link
        beq +
        sta drv_t
drv_g1: lda $0301
        sta drv_s
        lda drv_b
        eor #1
        sta drv_b
        jsr drv_job             ; read ahead (runs from the drive's irq)
        lda drv_b
        eor #1
        sta drv_b
        ldx #254                ; payload bytes in this sector
        bne ++
+
drv_g2: ldx $0301               ; last sector: index of its last byte
        dex
++      stx drv_n
        txa
        jsr drv_send
        ldy #0
drv_g3: lda $0302,y
        jsr drv_send
        iny
        cpy drv_n
        bne drv_g3
        lda drv_link
        beq drv_end
        lda drv_b
        eor #1
        sta drv_b
        jsr drv_wait
        bcc drv_loop
        jmp drv_err
drv_end:
        lda #0
        jsr drv_send
        jmp drv_exit
drv_err:
        lda #$ff
        jsr drv_send
drv_exit:
        lda #0
        sta $1800
        cli
        rts

drv_read:                       ; read drv_t/drv_s into buffer 0 and wait
        lda #0
        sta drv_b
        jsr drv_job
drv_wait:                       ; wait for the job of buffer drv_b, retry on errors
        ldy #5
-       ldx drv_b
        lda $00,x
        bmi -
        cmp #2
        bcc +                   ; 1 = fine
        dey
        beq ++
        lda #$80
        sta $00,x
        bne -
++      sec
        rts
+       clc
        rts
drv_job:                        ; queue a read of drv_t/drv_s into buffer drv_b
        lda drv_b
        asl
        tax
        lda drv_t
        sta $06,x
        lda drv_s
        sta $07,x
        ldx drv_b
        lda #$80
        sta $00,x
        rts

; send A (keeps Y)
drv_send:
        eor #$ff                ; a 1 written here pulls a line low = read as 0
        sta drv_tmp
        ldx #0
-       lda drv_tmp
        and #3
        stx drv_x
        tax
        lda drv_pair,x
        ldx drv_x
        sta drv_z,x
        lsr drv_tmp
        lsr drv_tmp
        inx
        cpx #4
        bne -
        sei
        lda #0
        sta $1800               ; release CLK: ready
        lda #$01
-       bit $1800               ; wait for DATA low
        beq -
        bit drv_z               ; (timing)
        nop
        lda drv_z
        sta $1800               ; +15
        nop
        nop
        lda drv_z+1
        sta $1800               ; +27
        nop
        nop
        lda drv_z+2
        sta $1800               ; +39
        nop
        nop
        lda drv_z+3
        sta $1800               ; +51
        nop
        nop
        nop
        nop
        nop
        nop
        lda #$08
        sta $1800               ; busy again
        cli
        rts
drv_pair: !byte $00,$08,$02,$0a ; bit pair -> CLK OUT (bit 3), DATA OUT (bit 1)
drv_name: !byte 0,0
drv_b:    !byte 0
drv_link: !byte 0
drv_t:    !byte 0
drv_s:    !byte 0
drv_n:    !byte 0
drv_x:    !byte 0
drv_tmp:  !byte 0
; drv_z must sit in zero page timing wise it does not matter (absolute)
drv_z:    !byte 0,0,0,0
}
fl_drvend:
