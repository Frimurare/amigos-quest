#!/bin/sh
# Pictures -> level and sprite files -> program -> amigo.d64
set -e
cd "$(dirname "$0")"
mkdir -p build
(cd tools && python3 sprites.py && python3 kitchen.py && python3 music.py)
${ACME:-$HOME/bin/acme} $ACMEFLAGS -l build/labels.txt src/main.asm
python3 tools/mkd64.py amigo.d64 "amigo" "amigo=build/amigo.prg" sprites=build/sprites.bin@5000 kitchen=build/kitchen.bin@3800
