; the title tune, loaded with the title picture (tools/pack.py puts it at $9400 in "ti")
        !to "build/blues.bin", plain
        * = $9400
        jmp $ae00               ; title/hiscore.asm: the list from the disk, then the tune
        jmp $ae03               ; the tune, then the key for the list
        jmp blues
        jmp blues_init
        !source "src/blues.asm"
