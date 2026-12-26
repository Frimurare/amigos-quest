# run by vicemon.py on the emulator machine: plays level 1 and takes pictures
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

go(110); v.poke(0x4800+19,[28]); v.poke(0x4d,[2]); v.poke(0x1c,[1]); time.sleep(.3)           # pretend the kitchen is done, score 000001
v.joy(16); time.sleep(.15); v.joy(0); t0=time.time(); time.sleep(.5)
s=wait(lambda s:s['x']==20 and s['won']==0 and s['left']==6,40); print('level 2 after',round(time.time()-t0,1),s,'level',v.peek(0x4d),'score',[c-27 for c in v.peek(0x480e,6)]); time.sleep(2.2); shot('c1')
print('woodpile',jump(50)); print('shelf',jump(40)); shot('c2')
go(62); print('car roof',jump(112)); shot('c3')
v.poke(0x16,[250]); go(150); print('roof',st())
go(178); v.joy(8); time.sleep(.9); v.joy(0); time.sleep(.6); print('bonnet?',st()); shot('c4')
s=st()
if s['y']!=115: go(205); print('up on the bonnet',jump(212))
go(228); print('crates',jump(262)); print('right shelf',jump(262)); shot('c5')
print('left to find',st()['left'])
for n in (0,1):
  for _ in range(25):
    v.poke(0x16,[250]); s=st()
    if s['mg'][n] or s['won']: break
    m=v.peek(0x20,6); f=m[n]+256*m[2+n]; my=v.peek(0x24+n)[0]
    print('mouse',n,f,my,'amigo',s['x'],s['y'])
    if n==0 and s['y']!=my:
        if s['y']>=163: go(20); jump(50)
        if st()['y']==115: go(50); jump(40)
        go(62); jump(112); continue
    if n==1 and s['y']!=my: go(56 if s['x']<150 else 280); v.joy(2); time.sleep(1.4); v.joy(0); continue
    if abs(f-s['x'])>50: go(f+(40 if s['x']>f else -40)); continue
    v.joy(8 if f>s['x'] else 4); time.sleep(.05); v.joy(16); time.sleep(.2); v.joy(0)
    if st()['mst'][n]: m=v.peek(0x20,6); go(m[n]+256*m[2+n])
print('end',st()); shot('c6')
if st()['won']:
    time.sleep(.5); v.joy(16); time.sleep(.15); v.joy(0); time.sleep(.5); s=wait(lambda s:s['x']==50 and s['left']==5,40); time.sleep(2.2); print('from the start',s,'level',v.peek(0x4d)); shot('c7')
