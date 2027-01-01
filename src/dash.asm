; ---------------------------------------------------------------- Doggy Dash by manvarg, for the snow and the robot. Packed with their levels, unpacked to DASH by src/tunes.asm
        !to "build/dash.bin", plain
        !source "build/dashmain.inc"
        * = $c900
        jmp dinit
        jmp dplay
        !source "src/music.asm"
        !if * > $cff0 { !error "too long: Doggy Dash" }
!warn "Doggy Dash ends at ", *
