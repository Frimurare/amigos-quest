#!/bin/sh
# builds the tune of the ending alone, records it in VICE: listen.sh out.wav [name]
cd "$(dirname "$0")/../.."; set -e; T=${2:-tune2}
[ -n "$2" ] || ~/bin/acme title/tune2.asm; python3 tools/mkd64.py build/$T.d64 tune tune=build/$T.prg
scp -q build/$T.d64 c64lab:/tmp/$T.d64
ssh c64lab "rm -f /tmp/$T.wav; DISPLAY=:99 timeout 250 x64sc -sound -sounddev wav -soundarg /tmp/$T.wav -soundrate 44100 -limitcycles $((100*985248)) -autostart /tmp/$T.d64 >/dev/null 2>&1" || true
scp -q c64lab:/tmp/$T.wav "$1"
