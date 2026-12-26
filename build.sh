#!/bin/sh
# Pictures -> level and sprite files -> program -> amigo.d64
set -e
cd "$(dirname "$0")"
mkdir -p build
(cd tools && python3 sprites.py && python3 kitchen.py && python3 carport.py && python3 garage.py && python3 hottub.py && python3 pipes.py && python3 music.py)
rm -f build/amigo.prg
${ACME:-$HOME/bin/acme} $ACMEFLAGS -l build/labels.txt src/main.asm
python3 tools/mkd64.py amigo.d64 "amigo" "amigo=build/amigo.prg" sp=build/sprites.bin@5000 l1=build/l1.bin@3700 l2=build/l2.bin@3700 l3=build/l3.bin@3700 l4=build/l4.bin@3700 l5=build/l5.bin@3700 l6=build/l6.bin@3700 l7=build/l7.bin@3700 l8=build/l8.bin@3700 l9=build/l9.bin@3700
