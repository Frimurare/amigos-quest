#!/usr/bin/env python3
"""Films real play in VICE, picture and sound, stopped once a frame (after tools/vice_record.py of Crank It).
usage next to vicemon.py: record.py amigo.d64 labels.txt outdir deer|tree|roof|kitchen|spa      then tools/clip.py outdir name.mp4"""
import json, os, re, struct, sys, time, zlib
from vicemon import Vice
disk, labels, out, scene = sys.argv[1:5]
os.makedirs(out, exist_ok=True)
L = {m.group(1): int(m.group(2), 16) for m in (re.match(r'\s*(\S+)\s*=\s*\$([0-9a-fA-F]+)', l) for l in open(labels)) if m}
class Rec(Vice):
    stepping = False
    def resume(self):
        if not self.stepping: super().resume()
    def resource(self, name, val):
        b = val.encode() if isinstance(val, str) else struct.pack('<I', val)
        self.cmd(0x52, bytes((0 if isinstance(val, str) else 1, len(name))) + name.encode() + bytes((len(b),)) + b); self.resume()
    def begin(self):
        self.cmd(0x12, struct.pack('<HHBBBB', L['sound'], L['sound'], 1, 1, 4, 0))
        self.stepping = True; self.frames = 0
        self.f = open(f'{out}/frames.z', 'wb'); self.z = zlib.compressobj(1); self.run_to_stop()
        pal = self.cmd(0x91, b'\1'); n = struct.unpack('<H', pal[:2])[0]; i = 2; self.pal = []
        for _ in range(n): self.pal.append(list(pal[i+1:i+4])); i += 1 + pal[i]
        self.resource('SoundDeviceArg', f'{out}/sound.wav'); self.resource('SoundDeviceName', 'wav')
        self.resource('SoundSampleRate', 44100); self.resource('Sound', 1)
    def run_to_stop(self):
        self.rid += 1; self.s.sendall(struct.pack('<BBIIB', 2, 2, 0, self.rid, 0xaa)); gone = False
        while True:
            h = self._read(12); self._read(struct.unpack('<I', h[2:6])[0])
            if h[6] == 0x63: gone = True
            elif h[6] == 0x62 and gone: return
    def frame(self, n=1):
        for _ in range(n):
            self.run_to_stop(); d = self.cmd(0x84, b'\1\0'); self.w, self.h = struct.unpack('<HH', d[4:8])
            self.f.write(self.z.compress(d[-self.w * self.h:])); self.frames += 1
            if self.frames > 2500: raise SystemExit('too long')
    def end(self):
        self.resource('Sound', 0); self.f.write(self.z.flush()); self.f.close()
        json.dump(dict(w=self.w, h=self.h, frames=self.frames, fps=985248 / (63 * 312), pal=self.pal), open(f'{out}/rec.json', 'w'))
v = Rec(disk, warp=False)
class S:                                  # what Amigo is doing
    def __init__(s): d = v.peek(0, 80); s.x = d[10] + 256 * d[11]; s.y = d[13]; s.g = d[16]; s.won = d[28]; s.left = d[30]; s.level = d[0x4d]; s.h = d[0x17]
def wait(c, t=60):
    e = time.time() + t
    while not c():
        if time.time() > e: raise SystemExit('timeout')
        time.sleep(.1)
def say(*a): print(v.frames, *a, S().__dict__, flush=True)
def walk(x):
    while abs(S().x - x) > 2: v.joy(8 if S().x < x else 4); v.frame()
    v.joy(0)
def rest(n): v.joy(0); v.frame(n)
def hop(x, upto=70, down=True):           # jump, and steer to x until he stands
    v.joy(1); v.frame(2)
    for _ in range(upto):
        s = S()
        if s.g: break
        v.joy(1 | (8 if s.x < x - 1 else 4 if s.x > x + 1 else 0)); v.frame()
    v.joy(0); v.frame(3); say('hop', x)
def to(level, x):
    v.poke(0x4d, [level - 1]); v.poke(0x1c, [1]); time.sleep(.4); v.joy(16); time.sleep(.2); v.joy(0)
    wait(lambda: S().level == level and S().x == x and not S().won and v.peek(0xd011)[0] & 0x10); time.sleep(.3)
P = lambda n, k=0: v.peek(L[n] + k)[0]
def deer():
    to(12, 60); v.begin(); v.poke(L['ot'] + 2, [150]); walk(100); rest(10)
    v.joy(16); v.frame(4); rest(26)                                # barks at it
    while not (P('ddir') == 2 and P('dex_') < 162): rest(1)
    v.joy(1); v.frame(2)
    for _ in range(70):
        s = S(); m = P('dex_') + 12
        if s.g: break
        v.joy(1 | (8 if s.x < m else 4 if s.x > m + 3 else 0)); v.frame()
    say('riding', P('riding')); rest(30); v.joy(18); v.frame(5); rest(12)      # and lets one go
    while not (P('ddir') == 0 and 92 < S().x < 135): rest(1)
    hop(126); rest(8); walk(142); hop(168); rest(6); walk(163); hop(140); rest(8); walk(142); hop(166); rest(8); walk(176); hop(196); rest(30)
    v.end()
def tree():
    to(13, 20); v.begin(); v.poke(L['ot'], [60, 200]); walk(162); hop(184); walk(196); walk(182); hop(124); walk(76); hop(56); walk(64); hop(96); walk(124); hop(184) ; walk(196); hop(200); walk(222); rest(20); walk(228)
    v.joy(8); v.frame(20); rest(40); v.end()
def roof():
    to(14, 60); v.begin(); walk(66); hop(58); walk(76); hop(96); walk(104); hop(118); walk(186); v.joy(1)
    while v.peek(0x3769)[0] != 7: v.frame()
    v.joy(0); say('chimney'); rest(20); walk(164); 
    while not S().g: v.frame()
    walk(174); hop(214); 
    T = [204, 214, 210, 170, 78, 66, 60, 150]
    for x in T:
        if P('csec') == 255: break
        for _ in range(90):
            s = S()
            if abs(s.x - x) < 3 or P('csec') == 255: break
            v.joy((8 if s.x < x else 4) | (1 if s.g and _ % 24 == 0 or not s.g else 0)); v.frame()
    v.joy(0)
    while v.peek(0x3769)[0] != 6: v.frame()
    rest(70); say('up again'); walk(230) ; rest(20); v.end()
def tap(bits, n=4, after=20): v.joy(bits); v.frame(n); rest(after)
def bark(): tap(16, 9, 24)
def kitchen():
    v.begin(); rest(25); bark(); bark(); walk(70); hop(110); hop(66); hop(110); tap(18, 5, 40); walk(222); hop(208); rest(8)
    for _ in range(90):                       # the mouse on the shelf
        m = v.peek(0x20, 6); f = m[0] + 256 * m[2]
        if abs(f - S().x) < 60: break
        rest(2)
    walk(S().x + (4 if f > S().x else -4)); bark(); walk(f); rest(6); walk(214); hop(262); walk(280); tap(18, 5, 45); say('kitchen'); v.end()
def swim(x, y, upto=170):
    for k in range(upto):
        s = S()
        if abs(s.x - x) < 6 and abs(s.y - y) < 8: break
        b = 8 if s.x < x - 3 else 4 if s.x > x + 3 else 0
        v.joy(b | (16 if s.y > y and k % 12 < 4 else 0)); v.frame()
    v.joy(0); say('swim', x, y)
def spa():
    to(6, 14); v.begin(); rest(15); v.joy(8)
    for _ in range(120):
        v.frame()
        if P('swim'): break
    rest(35); swim(32, 108); swim(80, 90, 60); tap(18, 5, 45); swim(168, 84); swim(210, 110, 70); tap(18, 5, 40); swim(256, 84); rest(30); v.end()

try:
    wait(lambda: v.peek(L['intitle'])[0] == 2); time.sleep(.6); v.joy(16); time.sleep(.3); v.joy(0)
    wait(lambda: S().h == 3 and S().left == 5 and v.peek(0xd011)[0] & 0x10); time.sleep(2)
    globals()[scene]()
finally:
    v.close()
