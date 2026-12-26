#!/bin/sh
# usage: vice.sh script.py outdir  - run the d64 in VICE on c64lab
cd "$(dirname "$0")/.."; mkdir -p "$2"
ssh c64lab 'rm -rf /tmp/amigo; mkdir -p /tmp/amigo'
scp -q amigo.d64 build/labels.txt "$1" tools/vicemon.py c64lab:/tmp/amigo/
ssh c64lab "cd /tmp/amigo && DISPLAY=:99 timeout 200 python3 vicemon.py amigo.d64 $(basename "$1")"
scp -q 'c64lab:/tmp/amigo/*.png' "$2/"
