; ---------------------------------------------------------------- Paws in the Dark (tools/paws.py), only the notes. Packed with its levels, unpacked to SONG2 by src/tunes.asm
        !to "build/paws.bin", plain
        * = $c900
        !source "build/paws.inc"
        !if * > $cff0 { !error "too long: Paws in the Dark" }
