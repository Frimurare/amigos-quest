; ---------------------------------------------------------------- The Claws of Fate (tools/doom.py), only the notes. Packed with its levels, unpacked to SONG2 by src/tunes.asm
        !to "build/doom.bin", plain
        * = $c900
        !source "build/doom.inc"
        !if * > $cff0 { !error "too long: The Claws of Fate" }
