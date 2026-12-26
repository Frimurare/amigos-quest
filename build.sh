#!/bin/sh
# Pictures -> level and sprite files -> program -> amigo.d64
set -e
cd "$(dirname "$0")"
mkdir -p build
(cd tools && python3 sprites.py && python3 kitchen.py && python3 sink.py && python3 carport.py && python3 garage.py && python3 hottub.py && python3 pipes.py && python3 music.py && python3 face.py && python3 pack.py)
rm -f build/amigo.prg amigo.d64
${ACME:-$HOME/bin/acme} $ACMEFLAGS -l build/labels.txt src/main.asm
python3 tools/mkd64.py amigo.d64 "amigo" "amigo=build/amigo.prg" ti=build/ti.bin@8000 sp=build/sprites.bin@5000 g1=build/g1.bin@7000 g2=build/g2.bin@7000 g3=build/g3.bin@7000
