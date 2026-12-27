#!/usr/bin/env python3
"""Films real play in VICE, picture and sound, stopped once a frame (after tools/vice_record.py of Crank It).
usage next to vicemon.py: record.py amigo.d64 labels.txt outdir deer|tree|roof|kitchen|spa|laundry|drum|sauna (these need cellar.txt, too)|bedroom|bedall (bed.txt)      then tools/clip.py outdir name.mp4"""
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
            if self.frames > (9000 if scene == 'bedall' else 2600): raise SystemExit('too long')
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
    n = 0
    while abs(S().x - x) > 2:
        v.joy(8 if S().x < x else 4); v.frame(); n += 1
        if S().won: break
        if n > 400: say('STUCK on the way to', x, bytes(v.peek(0x28, 8)).hex()); raise SystemExit('stuck')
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

LF = 'bed.txt' if scene.startswith('bed') else 'cellar.txt'
C = {m.group(1): int(m.group(2), 16) for m in (re.match(r'\s*(\S+)\s*=\s*\$([0-9a-fA-F]+)', l) for l in open(LF)) if m} if os.path.exists(LF) else {}
Q = lambda n, k=0: v.peek(C[n] + k)[0]
def put(n, *b): v.poke(C[n], list(b))
def till(f, n=300):
    for _ in range(n):
        if f(): return True
        v.frame()
    say('never came')
def push_to(f, bits=8, n=200):
    for _ in range(n):
        if f(): break
        v.joy(bits); v.frame()
    v.joy(0)
def laundry():
    to(15, 110); put('acool', 1); v.poke(C['ot'] + 1, [250]); v.poke(C['mt'], [200]); v.begin(); walk(138)
    till(lambda: Q('os') == 3 and Q('oy') > 108); bark(); rest(20)                                 # the spider, up again
    walk(196); v.poke(C['os'] + 1, [1]); v.poke(C['ot'] + 1, [20]); v.poke(C['ox'] + 1, [250, ]); till(lambda: Q('os', 1) == 2, 60); tap(18, 5, 45); say('floor spider', Q('os', 1))
    walk(285); hop(285); walk(262); hop(222); walk(216); hop(240); put('acool', 255); walk(112); v.poke(C['wst'], [0, 60]); hop(62); walk(66); hop(24); rest(4)
    push_to(lambda: Q('os', 4) == 1); rest(30); put('acool', 255); v.poke(C['ot'] + 1, [250]); v.joy(8)
    till(lambda: S().y > 60, 60); v.joy(0); till(lambda: S().g, 80); rest(5); walk(64); till(lambda: S().g and S().y == 163, 80); say('beside the basket', Q('ox', 4)); rest(4)
    push_to(lambda: Q('os', 4) == 3); say('hole shut'); rest(60); v.end()
def drum():
    to(15, 110); put('acool', 255); v.poke(C['ot'] + 1, [250]); v.poke(C['mt'], [250]); v.poke(C['wst'], [0, 100]); v.begin(); walk(38); rest(5); v.joy(1)
    till(lambda: v.peek(0x3769)[0] == 10); v.joy(0); say('drum'); rest(12)
    for k in range(600):
        if Q('csec') == 255: break
        s = S(); r = Q('rid')
        if r: v.joy(1 | (8 if s.x < 150 else 4) if Q('ly', r - 1) < 92 else 0)
        elif s.g:                                          # wait for a lifter that passes on the right, jump on
            c = [Q('lx', i) for i in range(3) if 105 < Q('ly', i) < 158]
            t = min(c, key=lambda x: abs(x - s.x)) if c else 148
            v.joy((8 if s.x < t else 4) | (1 if abs(t - s.x) < 34 and k % 10 < 5 else 0))
        else:
            c = [Q('lx', i) for i in range(3) if Q('ly', i) > s.y + 8]
            t = min(c, key=lambda x: abs(x - s.x)) if c else 148
            v.joy(1 | (8 if s.x < t - 1 else 4 if s.x > t + 1 else 0))
        v.frame()
    v.joy(0); say('time is up', Q('nth')); till(lambda: v.peek(0x3769)[0] == 8, 120); rest(80); v.end()
def sauna():
    to(16, 250); v.begin(); rest(20); walk(130); hop(118); hop(84); walk(58); till(lambda: Q('push') > 0, 60); rest(6); till(lambda: S().g, 90); rest(12)      # the foot
    if S().y == 163: walk(130)
    if S().y != 99: (hop(118) if S().y == 163 else 0); hop(84)
    walk(84); tap(6 & 4, 2, 3); tap(18, 5, 30); say('foot', Q('fs')); walk(24); walk(40); hop(16); walk(6); rest(4); walk(44)
    v.joy(8); till(lambda: S().g and S().y != 59, 90); say('down'); walk(126) if S().x < 150 else walk(130)
    v.poke(C['heat'], [190]); rest(12); v.joy(9); till(lambda: S().x >= 150, 60); v.joy(0); till(lambda: Q('wet') > 0, 60); say('bucket', Q('wet')); rest(4); till(lambda: S().g, 80); rest(10)
    walk(178); till(lambda: S().g, 60); tap(16, 9, 20); say('steam', Q('sst')); v.joy(9); till(lambda: S().x >= 206, 60); v.joy(0); till(lambda: S().y <= 27, 120); rest(10); v.joy(8); till(lambda: S().g, 80); v.joy(0); rest(4); walk(262); rest(40); say('shelf'); v.end()

DX = [164, 196, 228, 260, 292, 196, 228, 260]
def dooropen(d, left=14): return Q('dst', d) == 2 and Q('dt', d) >= left
def todoor(d, name=''):                   # waits for door d and jumps in
    for k in range(6):
        till(lambda: dooropen(d) and not Q('trap'), 900); hop(DX[d], 80); rest(3); s = S(); y = 51 if d < 5 else 83
        say('door', d, 'noise', Q('noise'), 'bones', [Q('dbone', i) for i in (1, 4, 6)])
        if s.y == y: return True
        if s.y > 125: return False
    return False
def onchest():
    walk(262); hop(288); rest(3); walk(290); rest(6); say('chest')
def bedroom():                            # for the film: a bark too many, the wave, the painting
    to(17, 216); v.poke(C['tmin'], [12]); v.begin(); rest(90); walk(178); rest(4); walk(148); rest(10); hop(118); rest(50); tap(16, 9, 60); say('noise', Q('noise')); rest(60); v.poke(0x48, [0]); tap(18, 5, 2)
    till(lambda: Q('wst') and Q('wx') + 56 >= S().x - 4, 400); v.joy(1); v.frame(6); v.joy(5)
    till(lambda: v.peek(0x3769)[0] == 12, 60); v.joy(0); say('painting'); rest(20); walk(50)
    till(lambda: Q('bx') < 70 and Q('bd') == 0, 200); v.joy(8); till(lambda: Q('rid'), 60); v.joy(0); say('boat', Q('rid')); rest(8); till(lambda: S().x > 100, 60); hop(118, 50); say('leaf', Q('nth')); rest(4); hop(98, 50); say('branch', Q('nth')); walk(110); hop(150); say("top", Q("nth")); walk(160); hop(206); walk(220)
    till(lambda: v.peek(0x3769)[0] == 11, 400); rest(60); say('out', Q('noise'))
    for k in range(4):                    # and three barks: they wake up
        if Q('cst'): break
        tap(16, 9, 14)
    till(lambda: Q('cst') == 0 and Q('noise') < 40, 300); rest(50); v.end()
def bedlull():                            # the lullaby from its first bar
    to(17, 216); v.poke(C['tmin'], [2]); v.begin(); rest(2300); v.end()
def bedlast():                            # only the bone under the bed is left, from the window sill
    to(17, 216); v.begin(); v.poke(0x1e, [1]); v.poke(0x0a, [3, 0]); v.poke(0x0d, [100]); rest(20); say('sill')
    for r in range(6):
        if S().won: break
        if S().y < 150: walk(110); say('a'); walk(170); say('b')
        till(lambda: S().g == 2, 90); walk(154); say('c', Q('os', 2), Q('ox', 2)); till(lambda: Q('os', 2) != 1 or Q('ox', 2) < 80, 600); say('d', Q('os', 2), Q('ox', 2)); walk(98); walk(154); say('under the bed', Q('noise'))
    say('DONE', S().won); rest(60); v.end()
def bedall():                             # the whole room with nothing but the stick
    to(17, 216); v.begin(); t = 0; rest(20)
    for r in range(16):
        T = [v.peek(L['taken'] + i)[0] for i in range(4)]; B = [Q('dbone', i) == 2 for i in (1, 4, 6)]; say('ROUND', r, 'taken', T, 'doors', B, 'clock', Q('tmin'), 'hearts', S().h)
        if S().won: break
        if not all(B) or not T[3] or not T[0]:
            if S().y > 60:
                onchest()
                if not todoor(7): continue
                if not B[2]: todoor(6); rest(4)
            if not B[1] and S().y == 83 and S().x > 240 or not B[1] and todoor(7): todoor(4)
            if S().y == 83: todoor(2 if S().x < 245 else 3)
            if S().y == 51:
                while S().y == 51 and S().x > 180:
                    d = DX.index(min(DX[:5], key=lambda x: abs(x - S().x)))
                    if not todoor(d - 1): break
            if S().y == 51: hop(140, 90); rest(20); say('lamp')
            continue
        if not T[2]:
            if S().y > 150: walk(150); hop(118)
            walk(80); rest(3); hop(60, 60); say('table'); walk(54); hop(18, 60); rest(4); hop(4, 60); rest(10); say('sill'); continue
        if S().y < 150: walk(110); walk(170)
        till(lambda: S().g == 2, 90); walk(154); till(lambda: Q('os', 2) != 1 or Q('ox', 2) < 80, 600); walk(98); walk(154); say('under the bed')
    say('DONE', S().won, 'clock', Q('tmin')); v.end()

try:
    wait(lambda: v.peek(L['intitle'])[0] == 2); time.sleep(.6); v.joy(16); time.sleep(.3); v.joy(0)
    wait(lambda: S().h == 3 and S().left == 5 and v.peek(0xd011)[0] & 0x10); time.sleep(2)
    globals()[scene]()
finally:
    v.close()
