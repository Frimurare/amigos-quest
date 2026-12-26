# run by vicemon.py on the emulator machine: plays levels 2: the kitchen sink and takes pictures
import re
L={m.group(1):int(m.group(2),16) for m in (re.match(r'\s*(\S+)\s*=\s*\$([0-9a-fA-F]+)',l) for l in open('/tmp/amigo/labels.txt')) if m}
def z(a,n=1): return v.peek(a,n)
def st(): d=z(0,64); return dict(x=d[0x0a]+256*d[0x0b],y=d[0x0d],g=d[0x10],h=d[0x17],left=d[0x1e],won=d[0x1c],mst=list(d[0x28:0x2a]),mg=list(d[0x2a:0x2c]),mx=d[0x20],idle=d[0x15],tick=d[2])
def wait(f,t=20):
    e=time.time()+t
    while time.time()<e:
        s=st()
        if f(s): return s
        time.sleep(.01)
    print('TIMEOUT',st()); return st()
def press_start():
    t0=time.time()
    while v.peek(L['intitle'])[0]!=2 and time.time()-t0<60: time.sleep(.1)
    print('title after',round(time.time()-t0,1)); time.sleep(.6); v.screenshot('/tmp/amigo/title.png'); v.joy(16); time.sleep(.2); v.joy(0); time.sleep(4); v.screenshot('/tmp/amigo/loading.png')
press_start()
def go(x,extra=0):
    s=st(); b=8 if s['x']<x else 4
    v.joy(b|extra); s=wait(lambda s:(s['x']>=x) if b==8 else (s['x']<=x)); v.joy(0); return s
def shot(n): v.screenshot(f'/tmp/amigo/{n}.png'); print(n,st(),flush=True)
t0=time.time()
wait(lambda s:s['h']==3 and s['left']==5,60); time.sleep(2.5); print('running after',round(time.time()-t0,1),'s real time'); shot('1_start')
def jump(x=None):               # straight up, then steer to x in the air
    v.joy(1); s0=st(); wait(lambda s:s['g']==0,3)
    if x is not None:
        b=8 if s0['x']<x else 4
        v.joy(1|b); wait(lambda s:(s['x']>=x) if b==8 else (s['x']<=x),4)
    v.joy(1); s=wait(lambda s:s['g']!=0,4); v.joy(0); return s


def nextlev(n,x0,left):
    v.poke(0x1c,[1]); time.sleep(.4); v.joy(16); time.sleep(.15); v.joy(0); time.sleep(.5)
    s=wait(lambda s:v.peek(0x4d)[0]==n and s['x']==x0 and s['won']==0 and s['left']==left,40); time.sleep(2.2); print('LEVEL',n,s,flush=True)
def J(name,x,y):                 # jump to x, tell if we ended at height y
    v.poke(0x16,[250]); s=jump(x); time.sleep(.3); s=st(); print(('ok  ' if s['y']==y else 'MISS'),name,s['x'],s['y'],'want',y,'left',s['left'],flush=True); return s['y']==y
def down():
    for _ in range(6):
        if st()['y']>=163: return
        v.joy(2); time.sleep(1.2); v.joy(0); time.sleep(.3)
def hunt(n,climb):
    for _ in range(14):
        v.poke(0x16,[250]); s=st()
        if s['mg'][n] or s['won']: return
        my=v.peek(0x24+n)[0]
        if s['y']!=my:
            down()
            if my<163: climb()
            continue
        m=v.peek(0x20,4); f=m[n]+256*m[2+n]
        if abs(f-s['x'])>50: go(f+(40 if s['x']>f else -40)); continue
        v.joy(8 if f>s['x'] else 4); time.sleep(.05); v.joy(16); time.sleep(.2); v.joy(0)
        if st()['mst'][n]: m=v.peek(0x20,4); go(m[n]+256*m[2+n])
    print('mouse',n,'NOT caught',st())


PH=L['phase']; DUG=L['dug']; BX=L['bx']
def info(): b=v.peek(BX,2); return dict(phase=v.peek(PH)[0],dug=v.peek(DUG)[0],bx=b[0]+256*b[1])
def take(n): v.poke(0x16,[0]); time.sleep(.05); shot(n)
def ok(): v.poke(0x16,[250])
v.poke(0x4d,[10]); nextlev(11,20,6); take('g0'); print(info())
ok(); J('veranda roof',40,67); go(56); time.sleep(.2); print('bone 1 left',st()['left'])
go(66); ok(); print('drift',J('low drift',126,83)); print('bone 2 left',st()['left']); take('g1')
ok(); J('up the cliff?',170,83); print('cliff stops',st())
go(130); v.joy(4); time.sleep(1.0); v.joy(0); time.sleep(1); print('down again',st(),info())
ok(); go(50); time.sleep(.3)
if v.peek(PH)[0]==0: go(60); time.sleep(.2)
print('started',info(),st()); time.sleep(.5); take('g2')
v.joy(8)
for i in range(4): time.sleep(.8); ok(); print(info(),st(),flush=True); take('g3_%d'%i)
v.joy(0); wait(lambda s:v.peek(PH)[0]==2,12); print('gone',info(),st()); take('g4')
v.joy(8); time.sleep(.3); v.joy(9); time.sleep(.3); print('jump in the tunnel',st()); shot('g5'); v.joy(0); time.sleep(.6)
def hunt(n):
    for i in range(40):
        ok(); s=st(); m=v.peek(0x20,6); fx=m[n]+256*m[2+n]; fy=m[4+n]
        if s['mg'][n]: print('mouse',n,'caught'); return
        if abs(s['x']-fx)<60 and abs(s['y']-fy)<18:
            v.joy(16); time.sleep(.15); v.joy(0); time.sleep(.15)
            if v.peek(0x28,2)[n]: go(fx); time.sleep(.2)
        else: go(max(0,min(290,fx-40 if s['x']<fx else fx+40)))
    print('mouse',n,'NOT caught')
if v.peek(0x24,2)[0]>150: hunt(0)
ok(); go(232); J('woodpile',264,123); print('bone 3 left',st()['left'])
ok(); J('shed roof',284,83); go(290); time.sleep(.3); print('ball left',st()['left']); take('g6')
go(262); time.sleep(.5); v.joy(4); time.sleep(1.2); v.joy(0); print('down from the woodpile',st()); ok(); go(74); go(60); J('tub',44,115); J('veranda roof',40,67); go(66); J('low drift',126,83); hunt(1); print('left',st()['left'],'open',v.peek(L['open'])[0]); take('g7')
ok(); go(90); time.sleep(1); ok(); go(280); s=wait(lambda s:v.peek(0x4d)[0]!=11,8); time.sleep(3); print('NEXT LEVEL',v.peek(0x4d)[0],st()); shot('g8')
