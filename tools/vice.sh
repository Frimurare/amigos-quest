#!/bin/sh
# usage: vice.sh script.py outdir  - run the d64 in VICE on c64lab; several can run at the same time
cd "$(dirname "$0")/.."; mkdir -p "$2"
N=$(basename "$1" .py); D=/tmp/amigo_$N; P=$((6510+$(printf %s "$N" | cksum | cut -d" " -f1)%400))
case $N in play[0-9]*) P=$((7000+${N#play}));; esac     # a port of its own: play8 and play12 used to get the same one
case $N in play59) RO=1;; esac      # a write protected disk
case $N in play39|play51|play58) NOPORT1=1;; esac      # it types on the keyboard
ssh c64lab "rm -rf $D; mkdir -p $D"
{ grep -q "^#lib" "$1" && cat tools/tlib.py; cat "$1"; } | sed "s#/tmp/amigo/#$D/#g" > "$2/$N.run.py"
scp -q ${SNAP:-.}/amigo.d64 ${SNAP:-build}/labels.txt tools/vicemon.py c64lab:$D/; scp -q ${SNAP:-build}/cellar.txt ${SNAP:-build}/bed.txt ${SNAP:-build}/liv.txt ${SNAP:-build}/off.txt ${SNAP:-build}/aqua.txt ${SNAP:-build}/rob.txt ${SNAP:-build}/srv.txt ${SNAP:-build}/birch.txt ${SNAP:-build}/frid.txt ${SNAP:-build}/food.txt ${SNAP:-build}/king.txt c64lab:$D/ || true; scp -q "$2/$N.run.py" c64lab:$D/run.py
clean() { ssh c64lab "pkill -f 'ip4://127.0.0.1:$P '" || true; }     # the emulator of a run that was cut off
clean
trap 'clean; scp -q "c64lab:$D/*.png" "$2/"; exit 1' TERM INT
ssh c64lab "cd $D && VICEPORT=$P NOPORT1=$NOPORT1 RO=$RO DISPLAY=:99 timeout 400 python3 vicemon.py amigo.d64 run.py"
scp -q "c64lab:$D/*.png" "$2/"
clean
