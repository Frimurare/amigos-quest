#!/bin/sh
# builds the tune of the ending alone, records it in VICE: listen.sh out.wav
cd "$(dirname "$0")/../.."; set -e
~/bin/acme title/tune2.asm; python3 tools/mkd64.py build/tune2.d64 tune tune=build/tune2.prg
scp -q build/tune2.d64 c64lab:/tmp/tune2.d64
ssh c64lab "rm -f /tmp/tune2.wav; DISPLAY=:99 timeout 250 x64sc -sound -sounddev wav -soundarg /tmp/tune2.wav -soundrate 44100 -limitcycles $((100*985248)) -autostart /tmp/tune2.d64 >/dev/null 2>&1" || true
scp -q c64lab:/tmp/tune2.wav "$1"
