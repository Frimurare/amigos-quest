#!/bin/sh
# every play test on the disk that is there now, two at a time (the emulator machine has two cores)
cd "$(dirname "$0")/.."; mkdir -p build/snap; cp amigo.d64 build/labels.txt build/cellar.txt build/bed.txt build/liv.txt build/off.txt build/aqua.txt build/rob.txt build/srv.txt build/birch.txt build/frid.txt build/food.txt build/king.txt build/snap/; export SNAP=build/snap     # you can go on building
for n in ${*:-56 55 54 53 52 51 50 49 48 47 46 45 44 43 42 41 40 39 38 37 36 35 34 33 32 31 30 29 28 27 26 25 24 23 19 20 21 22 18 17 16 14 15 13 6 11 3 7 10 5 12 8 9 2 .}; do echo $n; done | sed 's/^\.$//' | xargs -d '\n' -P2 -I{} sh -c 'timeout 420 sh tools/vice.sh tools/play{}.py build/t{}x > build/t{}x.log 2>&1; echo "play{} done $(date +%T)"'
