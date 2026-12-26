; the title tune, loaded with the title picture (tools/pack.py puts it at $9400 in "ti")
        !to "build/blues.bin", plain
        * = $9400
        jmp blues_init
        jmp blues
        !source "src/blues.asm"
