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
            if self.frames > (9000 if scene in ('bedall', 'livall', 'aquatank', 'aquacave', 'aqualair', 'robotall') or scene[:3] in ('ser', 'bir', 'fri', 'foo', 'kin') else 2600): raise SystemExit('too long')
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
def crab():                                # the crab at the last jet, with its choir; keeps near it and farts
    to(10, 20); v.begin(); v.joy(8)
    for _ in range(1150):
        s = S(); m = v.peek(0x20, 6); cx = m[0] + 256 * m[2]; cy = m[4]
        if v.peek(L['mgone'])[0] if 'mgone' in L else v.peek(0x2a)[0]: break
        tx = max(20, min(280, cx + (34 if s.x > cx else -34))); ty = cy - 10; k = v.frames
        near = abs(s.x - cx) < 46 and abs(s.y - cy) < 26 and v.peek(0x48)[0] == 0
        if near: v.joy(4 if s.x < cx else 8); v.frame(3); v.joy(18); v.frame(5); v.joy(0); v.frame(6); continue
        b = 8 if s.x < tx - 4 else 4 if s.x > tx + 4 else 0
        v.joy(b | (16 if s.y > ty and k % 12 < 4 else 0)); v.frame()
    rest(60); say('crab', P('hp')); v.end()

LF = {'ser': 'srv.txt', 'bir': 'birch.txt', 'fri': 'frid.txt', 'foo': 'food.txt', 'kin': 'king.txt'}[scene[:3]] if scene[:3] in ('ser', 'bir', 'fri', 'foo', 'kin') else 'rob.txt' if scene.startswith('robot') else 'aqua.txt' if scene.startswith('aqua') else 'bed.txt' if scene.startswith('bed') else 'liv.txt' if scene.startswith('liv') else 'cellar.txt'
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

def livall():                             # the whole living room with nothing but the stick, and the moon
    to(18, 200); v.begin(); rest(30)
    took = lambda i: v.peek(L['taken'] + i)[0]
    def rat():                            # the nearest rat on the floor he stands on: (distance, x, direction)
        me = S(); o = []
        for i in (0, 1):
            if Q('os', i) == 1 and abs(Q('oy', i) - me.y) < 6: x = Q('ox', i) + 256 * Q('oxh', i); o.append((abs(x - me.x), x, i))
        return min(o) if o else None
    def fight(n=60):                      # waits for a rat and jumps on it
        for _ in range(n):
            s = S(); r = rat()
            if not s.g: v.joy(0); v.frame(); continue
            if not r: v.joy(0); v.frame(3); continue
            d, x, i = r; to_me = (Q('od', i) == 0) == (x < s.x)
            if (34 <= d < 62) if to_me else d < 30:
                v.joy(1); v.frame(2)
                for _ in range(60):
                    s = S(); x = Q('ox', i) + 256 * Q('oxh', i) + (6 if Q('od', i) == 0 else -6)
                    if s.g or Q('os', i) != 1: break
                    v.joy((1 if s.y > 125 or v.peek(0x0f)[0] < 128 else 0) | (8 if s.x < x - 2 else 4 if s.x > x + 2 else 0)); v.frame()
                v.joy(0); v.frame(2); say('rat', Q('os', i), 'left', S().left); return
            if to_me and d < 34 and v.peek(0x16)[0] == 0: v.joy(16); v.frame(3); v.joy(0); v.frame(3); continue   # too close: bark
            v.joy(0); v.frame(2)
    def bounce(top, x):                   # on the sofa, up held until he has been as high as that, then steers to x
        t = 255
        for _ in range(900):
            s = S(); t = min(t, s.y) if not s.g else t
            v.joy(1 | (8 if s.x < 127 else 4 if s.x > 131 else 0)); v.frame()
            if s.y > 117 and t < 200:
                if t <= top + 14: break
                t = 255
        for _ in range(90):
            s = S(); v.joy(1 | (8 if s.x < x - 1 else 4 if s.x > x + 1 else 0)) if s.y < 112 else v.joy(1); v.frame()
            if S().g and S().y < 118: break
        v.joy(0); v.frame(3); say('bounced to', x)
    for r in range(200):
        s = S()
        if s.won or v.frames > 8200 or bytes(v.peek(0x4800, 4)) == b'GAME' or s.h == 0: break
        T = [took(i) for i in range(5)]; say('ROUND', r, T, 'rats to come', Q('tocome'), [Q('os', i) for i in (0, 1)], 'hearts', s.h)
        if v.peek(0x3769)[0] == 14:
            n = v.peek(0x378c)[0]
            while v.peek(0x3769)[0] == 14:
                s = S(); th = v.peek(L['th'], 14); co = v.peek(0x378c + 1, 14); ro = v.peek(0x378c + 15, 14)
                o = sorted((abs(co[i] * 8 - 4 - s.x) + (0 if s.y > ro[i] * 8 - 14 else 60), co[i] * 8 - 4) for i in range(n) if not th[i]); x = o[0][1] if o else s.x
                v.joy(1 * (v.frames % 8 < 5) * (s.g != 0) | (0 if s.g else 1) | (8 if s.x < x - 2 else 4 if s.x > x + 2 else 0)); v.frame(2)
            v.joy(0); say('back', Q('nth')); rest(30); continue
        if s.y != 35 and rat() and rat()[0] < 70: fight(); continue
        if s.y > 150:                     # on the floor
            if Q('tocome') or Q('os', 0) or Q('os', 1): walk(168); fight(40); continue
            if not T[4]: walk(212); hop(206, 60); continue
            if not all(T[:4]):
                walk(156); bounce(*((59, 112) if not T[1] or not T[0] else (8, 168))); continue
            walk(170 if s.x < 170 else 176); fight(20); continue
        if s.y in (131, 115) and not Q('used'):     # table or bench: into the television
            if s.y == 131: hop(244, 60); continue
            walk(250); till(lambda: Q('tvc') == 2 or rat() and rat()[0] < 60, 500)
            if Q('tvc') != 2: continue
            v.joy(1); v.frame(5); till(lambda: v.peek(0x3769)[0] == 14, 60); v.joy(0); say('MOON', v.peek(0x3769)[0])
            continue
        if s.y == 123 or s.y == 107:      # the sofa
            if not all(T[:4]): bounce(*((59, 112) if not T[1] or not T[0] else (8, 168))); continue
            walk(170); rest(20); continue
        if s.y == 59 and not T[1]:        # the branch to the left: up on the flower
            walk(100); till(lambda: Q('fo', 3) and Q('ft', 3) > 40, 700); hop(86, 60); rest(4); continue
        if s.y == 83 and not (T[2] and T[3]): walk(172); hop(174, 60); continue
        if s.y == 83: walk(226); till(lambda: S().g and S().y != 83, 40); continue
        if s.y == 35 and not T[2]: walk(196); continue
        if s.y == 35 and not T[3]: walk(204); hop(246, 60); walk(258); continue
        if s.y == 75 and not T[0]: walk(26); continue
        if s.y in (131, 115): walk(156)
        elif s.y == 43: walk(216)
        elif s.y == 75: walk(78)
        elif s.y == 35: walk(158)
        else: walk(170 if s.x > 130 else 50)
        till(lambda: S().g and S().y != s.y, 40)
    say('DONE', S().won); rest(40); v.end()

# ---- the living room at night: pushes socks down, jumps on the robot when it chokes, then takes the rest. Nothing but the stick
def robotall():
    to(23, 110); v.begin(); rest(20)
    took = lambda i: v.peek(L['taken'] + i)[0]
    rx = lambda: Q('ox', 2) + 256 * Q('oxh', 2) + 12          # so that Amigo's x is the same when he is over its middle
    hearts = S().h
    def step(x, up=0):                    # one frame towards x, jumps over the robot when it comes
        s = S(); b = 8 if s.x < x - 1 else 4 if s.x > x + 1 else 0
        if s.y > 140 and s.g and not Q('riding') and Q('rs') in (1, 2, 3):
            d = rx() - s.x; to_me = (Q('od', 2) == 0) == (d < 0)
            if abs(d) < (62 if Q('rs') == 3 else 46) and (to_me or b == (8 if d > 0 else 4)):
                v.joy(1 | b); v.frame(3)
                for _ in range(50):
                    s = S()
                    if s.g or Q('riding'): break
                    v.joy(1 | (4 if to_me and d > 0 and s.x > 8 else 8 if to_me and s.x < 288 else 0) if False else 1 | b); v.frame()
                return
        v.joy(b | up); v.frame()
    def go(x, n=300):
        y = S().y
        for _ in range(n):
            s = S()
            if abs(s.x - x) <= 2 and s.g or s.won or s.h == 0 or Q('rs') == 4 and Q('tk') == 0 and s.y > 140: break
            if y < 140 and s.y > y + 12 and s.g: break
            step(x)
        v.joy(0); v.frame()
    def bounce(top, x):                   # on the sofa, as in livall
        t = 255
        for _ in range(600):
            s = S(); t = min(t, s.y) if not s.g else t
            v.joy(1 | (8 if s.x < 105 else 4 if s.x > 115 else 0)); v.frame()
            if s.y > 117 and t < 200:
                if t <= top + 14: break
                t = 255
        for _ in range(90):
            s = S(); v.joy(1 | (8 if s.x < x - 1 else 4 if s.x > x + 1 else 0)) if s.y < 112 else v.joy(1); v.frame()
            if S().g and S().y < 118: break
        v.joy(0); v.frame(3); say('bounced to', x)
    def pump():                           # it chokes: down to it and on to its back
        for _ in range(260):
            s = S()
            if Q('rs') != 4 or Q('tk') or s.won or s.h == 0: break
            x = rx(); b = 8 if s.x < x - 2 else 4 if s.x > x + 2 else 0
            if not s.g: v.joy(b); v.frame(); continue
            if s.y > 150 and abs(s.x - x) < 36 and not Q('riding'): v.joy(1 | b); v.frame(3); continue
            if s.y < 150 and abs(s.x - x) < 14 or Q('riding') and False: v.joy(2); v.frame(7); v.joy(0); v.frame(2); continue
            if Q('riding'): v.joy(1); v.frame(3); continue
            v.joy(b); v.frame()
        v.joy(0); say('pumped', 'inside', Q('inside'), 'tk', Q('tk'))
    for r in range(120):
        s = S()
        if s.h != hearts: say('HEARTS', s.h); hearts = s.h
        if s.won or s.h == 0 or v.frames > 8500: break
        T = [took(i) for i in range(5)]
        if r % 1 == 0: say('ROUND', r, T, 'robot', Q('rs'), rx(), 'inside', Q('inside'), 'tk', Q('tk'), 'socks', [Q('skt', i) for i in range(4)])
        if Q('rs') == 4 and Q('tk') == 0: pump(); continue
        if Q('tk') in (3, 4):             # the bone
            for _ in range(140):
                if Q('tk') not in (3, 4): break
                x = Q('ox', 3) + 256 * Q('oxh', 3); s = S()
                if s.y < 150 and s.g and not Q('riding') and abs(s.x - x) < 30: v.joy(2); v.frame(7); continue
                step(x)
            v.joy(0); continue
        if Q('inside') and Q('tk') in (1, 2):     # up out of its way until it has taken the sock
            if s.y > 150: go(200); hop(200); continue
            rest(6); continue
        if s.y > 140 and s.g:             # from the floor: the table, or the sofa for the branch to the left
            if Q('inside') and Q('skt', 2) == 0 or not all((T[4], T[2], T[3])) and (not Q('inside') or Q('skt', 3) == 0): go(205); hop(205) if S().y > 150 else None
            else: go(120); hop(112) if S().y > 150 else None
            continue
        if s.y == 131:                    # the table
            if not T[4] and s.x < 206: go(208)
            hop(180); continue
        if s.y == 83:                     # the lower branch, a sock at its end
            if Q('inside') and Q('skt', 2) == 0: go(190); continue
            if not (T[2] and T[3]) or Q('inside') and Q('skt', 3) == 0: go(180); hop(185); continue
            go(150); continue
        if s.y == 35:
            if not T[2]: go(176); continue
            if not T[3] or Q('inside') and Q('skt', 3) == 0: go(206); hop(246); continue
            go(150); continue
        if s.y == 43:                     # on the television
            if not T[3] or Q('inside') and Q('skt', 3) == 0: go(276); continue
            go(210); continue
        if s.y == 123 or s.y == 107:      # the sofa
            if not (T[0] and T[1]) or Q('inside') and (Q('skt', 1) == 0 or Q('skt', 0) == 0): bounce(59, 100); continue
            go(170); continue
        if s.y == 59:
            if not T[1]: go(80); hop(80); continue
            if not T[0] or Q('inside') and Q('skt', 0) == 0: go(76); go(38); continue
            if Q('inside') and Q('skt', 1) == 0: go(102); continue
            go(140); continue
        if s.y == 75: go(22) if not T[0] else go(74); continue
        if s.y == 115: go(212); continue
        if Q('riding') or s.y == 151: hop(200 if s.x > 160 else 112); continue
        go(s.x + 20); rest(2)
    say('DONE', S().won, 'hearts', S().h); rest(60); v.end()

# ---- the shrimp tank, the cave and the lair, nothing but the stick: finds its way through the water by itself
def aqua(kind):
    A = [v.peek(0x3c00 + 40 * r, 40) for r in range(25)]; wet = lambda c, r: 0 <= c < 40 and 2 < r < 25 and A[r][c] & 3 != 3
    free = {(c, r) for c in range(40) for r in range(25) if all(wet(c + i, r + j) for i in (-1, 0, 1) for j in (-1, 0, 1))}
    if kind == 16: free = {(c, r) for c, r in free if r > 5}
    H = [(v.peek(C['hyd_x'] + i)[0], v.peek(C['hyd_y'] + i)[0]) for i in range(4)] if kind == 17 else []; mem = dict(pause=0, last=None, same=0)
    cell = lambda s: ((s.x + 12) // 8, (s.y + 10) // 8)
    def path(a, b):
        near = lambda p: min(free, key=lambda q: abs(q[0] - p[0]) + abs(q[1] - p[1]))
        a, b = near(a), near(b); D = {b: 0}; F = [(0, b)]; import heapq
        cost = lambda q: 1 + sum(12 for x, y in H if abs(q[0] - x - .5) < 3.2 and abs(q[1] - y - .5) < 3.2)
        while F:
            d, q = heapq.heappop(F)
            if d > D[q]: continue
            if q == a: break
            for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (q[0] + i, q[1] + j)
                if n in free and d + cost(n) < D.get(n, 1e9): D[n] = d + cost(n); heapq.heappush(F, (D[n], n))
        o = [a]
        while o[-1] != b and len(o) < 200:
            q = o[-1]; o.append(min(((q[0] + i, q[1] + j) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (q[0] + i, q[1] + j) in D), key=lambda n: D[n]))
        return o
    def steer(x, y, s):
        b = 8 if s.x < x - 2 else 4 if s.x > x + 2 else 0
        v.joy(b | (16 if s.y > y and v.frames % 12 < 4 else 0)); v.frame()
    def toward(c, r):                     # one frame on the way to that cell
        s = S(); o = path(cell(s), (c, r)); n = o[min(2, len(o) - 1)]
        for i in range(4):                # a hydra on the way that is awake: wait
            hx, hy = H[i] if H else (99, 99)
            if any(abs(q[0] - hx - .5) < 3 and abs(q[1] - hy - .5) < 3 for q in o[1:5]) and not any(abs(o[0][0] - hx - .5) < 3 and abs(o[0][1] - hy - .5) < 3 for _ in (0,)) and not 0 < Q('ht_', i) < 70: n = o[0]
        steer(n[0] * 8 - 8, n[1] * 8 - 8, s)
    def foes():
        s = S(); F = []
        for i in range(4):
            if Q('os', i) in (1, 2) and Q('ot', i) == 0: F.append((abs(Q('ox', i) + 256 * Q('oxh', i) - s.x) + abs(Q('oy', i) - s.y), i))
        return sorted(F)
    v.begin(); hearts = S().h
    while True:
        s = S()
        if s.h != hearts: say('HEARTS', s.h, 'air', Q('air')); hearts = s.h
        if s.won or s.h == 0 or s.level != 4 + kind or v.frames > 8800: break
        if v.frames % 250 == 0: say('left', s.left, 'air', Q('air'), 'foes', foes()[:2], 'nymph', Q('bs'), Q('bhp'))
        if kind != 18 and mem['pause'] == 0 and foes() and foes()[0][0] < 44 and v.peek(0x48)[0] == 0: v.joy(18); v.frame(4); mem['pause'] = 70; v.joy(0); continue
        mem['pause'] = max(0, mem['pause'] - 1)
        if kind != 18 and foes() and foes()[0][0] < 40 and mem['pause']:      # out of its way
            i = foes()[0][1]; x = Q('ox', i) + 256 * Q('oxh', i); c, r = cell(s); toward(c + (3 if s.x > x else -3), r - 2); continue
        if Q('air') < 80 or mem.get('breathe'):
            mem['breathe'] = Q('air') < 230; best = min(((len(path(cell(s), (c, r))), c, r) for c, r in free if A[r][c] == 4 and (c + r) % 3 == 0), default=None)
            if best: toward(*best[1:]); continue
        if kind == 18 and Q('os', 4):
            bs, x, y = Q('bs'), Q('ox', 4) + 256 * Q('oxh', 4), Q('oy', 4)
            if bs == 3: toward((x + 24) // 8, (y + 10) // 8); (v.joy(18), v.frame(4)) if abs(x + 12 - s.x) < 30 and abs(y - s.y) < 14 and v.peek(0x48)[0] == 0 else None; continue
            if bs in (1, 2): steer(s.x, y - 44 if y > 90 else y + 44, s); continue
            if bs == 4: toward(cell(s)[0], cell(s)[1] - 1); continue
        T = [(v.peek(0x3700 + 24 + i)[0] // 4, v.peek(0x3700 + 30 + i)[0] // 8) for i in range(v.peek(0x3716)[0]) if not v.peek(L['taken'] + i)[0]]
        if kind == 17: T += [(v.peek(C['lmp_x'] + i)[0] + 1, v.peek(C['lmp_y'] + i)[0] + 1) for i in range(5) if not Q('lit', i)]
        if T: b = min(T, key=lambda t: len(path(cell(s), t))); toward(*b)
        elif s.left and foes(): i = foes()[0][1]; toward((Q('ox', i) + 256 * Q('oxh', i)) // 8, Q('oy', i) // 8)
        elif s.left: toward(20, 9)
        else: toward(v.peek(0x3700 + 103)[0] // 4, v.peek(0x3700 + 104)[0] // 8)
    say('DONE', 'level', S().level, 'won', S().won); rest(30) if S().level == 4 + kind else None; v.end()
def aquatank(): to(20, 140); aqua(16)
def aquacave(): to(21, 20); aqua(17)
def aqualair(): to(22, 20); aqua(18)

class Bot:                                # a player with a stick for the last levels: walks, waits, barks at what is in his way
    def __init__(s, n): s.n = n; s.h = S().h
    def foes(s): return [(Q('ox', i) + 256 * Q('oxh', i), Q('oy', i), Q('os', i), i) for i in range(s.n) if Q('os', i)]
    def look(s):
        h = S().h
        if h != s.h: say('HEARTS', h); s.h = h
        return S().won or h == 0
    def go(s, x, n=500, bad=(1, 4), hold=0, stop=None):
        y = S().y
        for _ in range(n):
            a = S()
            if s.look() or abs(a.x - x) <= 2 or a.g and a.y > y + 12 or stop and stop(): break
            b = 8 if a.x < x else 4; near = [f for f in s.foes() if f[2] in bad and abs(f[1] - a.y) < 14 and abs(f[0] - a.x) < 52 and (f[0] > a.x) == (b == 8)]
            if near and a.g and v.peek(0x13)[0] == 0: v.joy(b); v.frame(); v.joy(16); v.frame(9); v.joy(0); v.frame(3); continue
            v.joy(b | hold); v.frame()
        v.joy(0); v.frame()
        return S()
    def until(s, f, n=500, joy=0):
        for _ in range(n):
            if f() or s.look(): break
            v.joy(joy); v.frame()
        v.joy(0)
    def fall(s): v.joy(2); v.frame(8); v.joy(0); s.until(lambda: S().g, 90)
def serverall():
    to(24, 192); v.begin(); rest(20); b = Bot(4); calm = lambda k: (lambda: Q('sf', k) == 0 and ((v.peek(0x1d)[0] + [0, 90, 170][k]) & 255) < 190)
    b.go(120); say('floor bone'); b.go(204); b.go(238); b.until(lambda: S().y < 29, 200); rest(25); b.go(188); say('upper machine'); b.until(calm(0)); b.go(156); say('yellow'); rest(20); b.go(100); b.go(136); b.fall()
    say('middle'); b.go(146); b.until(calm(1)); b.go(172); say('purple'); rest(20); b.go(108); b.go(130); b.fall(); say('lower'); b.go(154); b.until(calm(2)); b.go(180); say('red'); rest(20)
    b.go(120); hop(116); b.go(60); b.until(lambda: S().y < 29, 200); rest(20); b.go(92, hold=0); say('left fan')
    b.go(206); b.go(214); b.until(lambda: S().g, 80, 2); b.go(236); b.until(lambda: S().y < 100, 300); b.go(276); b.until(lambda: S().g, 80); b.go(276); say('DONE', 'left', S().left); rest(60); v.end()

def birchall():
    to(25, 144); v.begin(); rest(20); b = Bot(5); X = range(92, 205, 8); goal = 144
    while not Q('attop') and not b.look() and v.frames < 5000:
        s = S(); cy = Q('cy'); F = [(Q('os', i), Q('ox', i) + 256 * Q('oxh', i), Q('oy', i), Q('ot', i), Q('ob', i)) for i in range(5)]; cost = {}
        for x in X:
            c = abs(x - s.x) / 8 + abs(x - 148) / 60
            for k, ox, oy, ot, ob in F:
                if k in (1, 2) and oy < cy + 14 and abs(ox - x) < 20: c += 60
                if k == 5 and cy - 70 < oy < cy - 2 and abs(ox - x) < 22: c += 40
                if k == 4 and cy - 40 < oy < cy + 12 and abs(ox - x) < 26: c += 30
                if k == 6 and oy < cy + 6: c += abs(ox - x) / 4 - 10
            cost[x] = c
        goal = min(X, key=cost.get); m = [f for f in F if f[0] == 3 and f[3] == 0 and abs(f[1] - s.x) < 80 or f[0] == 3 and not Q('ot', 0) and abs(f[1] - s.x) < 60]
        if m and v.peek(0x13)[0] == 0: v.joy(16); v.frame(8); v.joy(0); v.frame(1); continue
        v.joy((8 if s.x < goal - 1 else 4 if s.x > goal + 1 else 0) | 1); v.frame()
        if v.frames % 200 == 0: say('height', Q('hs'))
    v.joy(0); say('at the top'); b.until(lambda: S().level == 25 and v.peek(0xd011)[0] & 0x10 and S().y > 150, 200); rest(20); goto = lambda *a: [b.go(a[0]), hop(a[1])]
    b.n = 2
    goto(76, 82); goto(96, 104); b.go(80); goto(84, 60); b.go(44); b.go(100, hold=0); b.until(lambda: S().g, 90); b.go(176); goto(178, 192); b.go(236); goto(212, 216); b.go(230); b.go(184); goto(180, 150); say('nest', S().left)
    for x in (44, 230):
        if S().left and not S().won: b.go(x); b.until(lambda: S().g, 90); say('left', S().left)
    say('DONE', 'left', S().left); rest(60); v.end()

def fridgeall():
    to(26, 60); v.begin(); rest(20); b = Bot(3)
    egg = lambda: (Q('ox', 3) + 256 * Q('oxh', 3), Q('oy', 3)) if Q('os', 3) else None
    def ice(x, tol=6, n=400, y=None):     # skates to x and brakes in time; jumps over eggs, and mould when it is dark
        for _ in range(n):
            s = S(); w = Q('svf') + 256 * Q('svl'); w = (w - 65536 if w > 32767 else w) / 256; e = egg()
            if b.look() or abs(s.x - x) <= tol and abs(w) < .5 and s.g or y and s.g and s.y > y: break
            stop = s.x + w * abs(w) * 256 / 9 / 2 * .7; j = (8 if stop < x - 2 else 4 if stop > x + 2 else 0)
            bad = [e] if e else []; bad += [(Q('ox', i) + 256 * Q('oxh', i), Q('oy', i)) for i in range(3) if Q('os', i) == 1 and Q('dark')]
            up = any(abs(q[1] - s.y) < 14 and abs(q[0] - s.x) < 34 for q in bad) if s.g else s.y > 16 and v.peek(0x0f)[0] > 127
            v.joy(j | (1 if up else 0)); v.frame()
        v.joy(0)
    def leap(x):                          # up through the shelf above, x afterwards
        v.joy(1); v.frame(2)
        for _ in range(70):
            s = S()
            if s.g or b.look(): break
            w = Q('svf') + 256 * Q('svl'); w = (w - 65536 if w > 32767 else w) / 256; t = s.x + w * 16; v.joy(1 | (8 if t < x - 2 else 4 if t > x + 2 else 0)); v.frame()
        v.joy(0); v.frame(); say('leap', x)
    def climb(y, x):                      # to the shelf at height y
        for _ in range(8):
            s = S()
            if s.y <= y or b.look(): break
            tgt = {163: 190, 123: 160, 83: 170}.get(s.y, s.x) if s.y != y else x
            ice(tgt, 14); leap(tgt)
    def lamp():
        if Q('dark') and S().y == 43: ice(122, 10); leap(122); say('the lamp', Q('dark'))
    def squash(i, y):
        for _ in range(10):
            if Q('os', i) != 1 or b.look(): return
            climb(y, 0); lamp() if S().y == 43 else None
            if Q('dark'): climb(43, 122); lamp(); (ice(262, 8, y=60) if y > 43 else None); rest(10); 
            while S().y < y and not b.look(): v.joy(2); v.frame(8); v.joy(0); b.until(lambda: S().g, 80)
            x = Q('ox', i) + 256 * Q('oxh', i); s = S(); side = x - 34 if x > 60 else x + 34
            if abs(s.x - x) > 60: ice(side, 12)
            leap(x); say('mould', i, Q('os', i))
    ice(226, 5); say('floor bone')
    climb(123, 60); ice(34, 6); say('left', S().left); squash(2, 123); climb(83, 200); ice(214, 6); squash(1, 83); climb(43, 140); ice(134, 6); squash(0, 43); lamp()
    for _ in range(12):
        if S().won or b.look(): break
        climb(43, 200); ice(190, 8); v.joy(8); b.until(lambda: S().x > 212, 60, 8); v.joy(9); b.until(lambda: S().x > 262, 50, 9); say('across', S().left); b.until(lambda: S().g, 80)
        if S().left and Q('taken') == 0 if False else False: pass
    say('DONE', 'left', S().left); rest(50); v.end()

def foodall():
    to(27, 20); v.begin(); rest(20); b = Bot(0)
    ob = lambda i: (Q('os', i), Q('ox', i) + 256 * Q('oxh', i), Q('oy', i))
    def threat(s):                        # a cork that comes along: jump
        for i in (0, 1):
            o, x, y = ob(i)
            if o == 2 and abs(y - s.y) < 16 and 0 < abs(x - s.x) < 40 and (Q('od', i) == 2) == (x > s.x): return True
    def go(x, n=600, tol=2, air=0):
        for _ in range(n):
            s = S()
            if b.look() or abs(s.x - x) <= tol and s.g: break
            j = 8 if s.x < x - tol else 4 if s.x > x + tol else 0; m = [i for i in (0, 1) if v.peek(0x2a + i)[0] == 0 and v.peek(0x28 + i)[0] == 0 and abs(v.peek(0x24 + i)[0] - s.y) < 12 and abs(v.peek(0x20 + i)[0] + 256 * v.peek(0x22 + i)[0] - s.x) < 50]
            o, gx, gy = ob(2)
            if s.g and o == 1 and abs(gx - s.x) < 26 and abs(gy - s.y) < 14 and v.peek(0x48)[0] == 0: v.joy(18); v.frame(4); v.joy(0); v.frame(10); say('puff', Q('os', 2)); continue
            if s.g and o == 1 and abs(gx - s.x) < 40 and v.peek(0x13)[0] == 0 and v.peek(0x48)[0]: v.joy(16); v.frame(9); v.joy(0); v.frame(2); continue
            if m and s.g and v.peek(0x13)[0] == 0: v.joy(j); v.frame(); v.joy(16); v.frame(9); v.joy(0); v.frame(3); say('bark', m); continue
            v.joy(j | (1 if threat(s) or not s.g and air else 0)); v.frame()
        v.joy(0); v.frame(); return S()
    def lift(i):                          # onto the bottle, up with the foam
        x = (76, 212)[i]; c = 0
        while S().y > 70 and c < 12 and not b.look():
            c += 1
            go(x + (22 if i == 0 else -22)); b.until(lambda: Q('ls', i) == 0, 700); go(x + (22 if i == 0 else -22))
            hop(x)
            if Q('rid') != i + 1: continue
            b.until(lambda: Q('ls', i) == 3 or not Q('rid'), 200); say('up', i, Q('rid')); break
    go(100); [go(v.peek(0x20)[0], tol=6) for _ in range(6) if v.peek(0x2a)[0] == 0]; go(112); say('floor'); go(150); hop(150); say('shelf'); go(238); say('sausage'); lift(1); go(256); say('bone right')
    go(236); v.joy(5); b.until(lambda: S().x < 200, 60, 5); b.until(lambda: S().g, 60)
    for _ in range(6):
        if v.peek(0x2b)[0] == 0: go(v.peek(0x21)[0], tol=6)
    go(176); hop(176); say('high bone')
    go(104)
    if S().y == 59: v.joy(5); b.until(lambda: S().x < 74, 60, 5); b.until(lambda: S().g, 60)
    if S().y > 70: lift(0)
    go(56); say('left bone')
    for _ in range(20):
        if S().won or b.look(): break
        if S().y > 70: lift(0); go(56)
        o, gx, gy = ob(2)
        if o == 1: d = 8 if gx < S().x else 4; v.joy(d); v.frame(2); v.joy(0); b.until(lambda: abs(ob(2)[1] - S().x) < 20 and abs(ob(2)[2] - S().y) < 14, 200); v.joy(18); v.frame(4); v.joy(0); v.frame(20); say('puff', Q('os', 2))
        else: rest(30)
    say('DONE', 'left', S().left); rest(60); v.end()

def kingall():
    to(28, 40); v.begin(); rest(10); b = Bot(0); kx = lambda: Q('ox') + 256 * Q('oxh') + 12; k = lambda: Q('ks')
    def fight():                              # keeps away, turns his tail to the king and lets go when he is near
        for _ in range(3000):
            s = S(); st = k(); d = kx() - s.x
            if b.look() or st in (6, 8, 9): return
            ch = (Q('os', 1) == 1, Q('ox', 1) + 256 * Q('oxh', 1), Q('oy', 1))
            if st == 4 and s.g and s.y > 150 and Q('oy') > 112 and Q('ovl') < 128: v.joy(1); v.frame(); continue
            if not s.g: v.joy(1); v.frame(); continue
            if ch[0] and abs(ch[1] - s.x) < 40 and abs(ch[2] - s.y) < 60 and Q('ovl', 1) < 128: v.joy(4 if ch[1] > s.x and s.x > 30 or s.x > 270 else 8); v.frame(); continue
            if v.peek(0x48)[0] == 0 and abs(d) < 62 and st < 4 and s.y > 150:
                v.joy(4 if d > 0 else 8); v.frame(2); v.joy(0); v.frame(1); v.joy(18); v.frame(4); v.joy(0); say('puff', st); v.frame(3); continue
            if abs(d) < 60 and v.peek(0x48)[0]:                               # not ready yet: away
                j = 4 if d > 0 else 8
                if s.x < 26 and j == 4 or s.x > 276 and j == 8: v.joy(1 | (8 if j == 4 else 4)); v.frame(); continue
                v.joy(j); v.frame(); continue
            v.joy(0); v.frame()
    for n in range(8):
        fight()
        if b.look() or k() in (8, 9): break
        say('dizzy', n); s = S(); side = -34 if s.x < kx() else 34
        b.go(max(20, min(280, kx() + side)), 200); hop(kx()); say('crowns', Q('crowns')); b.until(lambda: S().g, 60)
        if k() == 7: b.go(kx() - 90 if kx() > 150 else kx() + 90, 80)
    say('small rat', S().left); rest(30); b.go(60); hop(60); b.go(46); b.go(72); hop(88); say('balcony', S().left); b.go(72); hop(72); b.go(214); hop(214); say('up', S().left); b.go(240); b.until(lambda: S().g, 90); b.go(246)
    say('DONE', 'left', S().left); rest(150); v.end()

def over():                               # the churchyard: labels.txt with o_frame out of build/over.txt
    v.poke(L['lives'], [1]); v.poke(0x17, [1]); v.poke(0x4800+14, [27, 27, 34, 28, 27, 27]); v.poke(0x4d, [18]) if 0 else None
    while v.peek(0x4800, 4) != bytes([7, 1, 13, 5]): v.poke(0x16, [0]); d = v.peek(0x20)[0]; v.poke(0x0a, [d, 0]); v.poke(0x0d, [163]); time.sleep(.1)
    v.poke(0x4d, [18]); wait(lambda: v.peek(0x5c00+22*40)[0] == 0x10 and v.peek(0xd011)[0] & 0x30 == 0x30 and v.peek(0xdd00)[0] & 3 == 2); L['sound'] = L['o_frame']; v.begin(); v.frame(420)
    for c in 'ULF': v.pokes((0x0277, [ord(c)]), (0xc6, [1])); v.frame(25)
    v.frame(1500); v.end()

try:
    wait(lambda: v.peek(L['intitle'])[0] == 2); time.sleep(.6); v.joy(16); time.sleep(.3); v.joy(0)
    wait(lambda: S().h == 3 and S().left == 5 and v.peek(0xd011)[0] & 0x10); time.sleep(2)
    globals()[scene]()
finally:
    v.close()
