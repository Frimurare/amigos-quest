#!/bin/sh
# usage: listen.sh out.wav seconds - record the sound of the running game (no joystick) in VICE
cd "$(dirname "$0")/.."
scp -q amigo.d64 c64lab:/tmp/amigo_l.d64
ssh c64lab "DISPLAY=:99 timeout 300 x64sc -sound -sounddev wav -soundarg /tmp/amigo.wav -soundrate 44100 -limitcycles $(( ($2+15)*985248 )) -autostart /tmp/amigo_l.d64 >/dev/null 2>&1; ls -la /tmp/amigo.wav"
scp -q c64lab:/tmp/amigo.wav "$1"
