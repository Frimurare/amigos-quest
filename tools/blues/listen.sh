#!/bin/sh
# builds the title tune alone, records it in VICE: listen.sh out.wav
cd "$(dirname "$0")/../.."; set -e
~/bin/acme title/tune.asm; python3 tools/mkd64.py build/tune.d64 tune tune=build/tune.prg
scp -q build/tune.d64 c64lab:/tmp/tune.d64
ssh c64lab "rm -f /tmp/tune.wav; DISPLAY=:99 timeout 250 x64sc -sound -sounddev wav -soundarg /tmp/tune.wav -soundrate 44100 -limitcycles $((105*985248)) -autostart /tmp/tune.d64 >/dev/null 2>&1" || true
scp -q c64lab:/tmp/tune.wav "$1"
