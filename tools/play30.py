# run by vicemon.py on the emulator machine: the sounds of Amigo, and game over in the backyard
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


def place(x,y): v.poke(0x0a,[x&255,x>>8]); v.poke(0x0d,[y])
def level(n):
    v.poke(0x4d,[n-1]); v.poke(0x1c,[1]); time.sleep(.4); v.joy(16); time.sleep(.15); v.joy(0)
    e=time.time()+40
    while time.time()<e and not (v.peek(0x4d)[0]==n and st()['won']==0 and v.peek(0xd011)[0]&0x10): time.sleep(.1)
    time.sleep(2.5); print('LEVEL',v.peek(0x4d)[0],st(),flush=True)
def heard(bits,secs=.9):          # which sounds are there while the stick is held a moment
    v.poke(0x16,[250]); v.poke(0x48,[0,0]); got=[]; e=time.time()+secs; v.joy(bits); rel=time.time()+.15; up=False
    while time.time()<e:
        a=v.peek(0x1a)[0]
        if a and a not in got: got.append(a)
        if not up and time.time()>rel: v.joy(0); up=True
        time.sleep(.005)
    v.joy(0); time.sleep(.8); return got
def want(name,got,n): print('ok  ' if n in got else 'MISS',name,'sounds',got,'want',n,flush=True)
SPR=v.peek(0x6400,0x900)
want('bark in the kitchen',heard(16),1); want('fart in the kitchen',heard(18),14)
level(12); print('deer sprites in',v.peek(0x6400,0x900)!=SPR,'code in',v.peek(L['ovlon'])[0]!=0)
want('bark in the backyard',heard(16),1); want('fart in the backyard',heard(18),14)
v.poke(L['lives'],[1]); v.poke(0x17,[1]); place(14,115); v.poke(0x16,[0]); e=time.time()+8
while time.time()<e and list(v.peek(0x4800,4))!=[7,1,13,5]: time.sleep(.1)
print('game over on the screen',list(v.peek(0x4800,4))==[7,1,13,5]); shot('o1'); time.sleep(2.5); v.joy(16); time.sleep(.2); v.joy(0)
s=wait(lambda s:v.peek(0x4d)[0]==1 and s['h']==3 and s['left']==5 and s['won']==0,40); time.sleep(2.5)
print('level',v.peek(0x4d)[0],'lives',v.peek(L['lives'])[0],'sprites back',v.peek(0x6400,0x900)==SPR,'code away',v.peek(L['ovlon'])[0]==0,s); shot('o2')
level(7); place(150,110); time.sleep(.3); print('swims',v.peek(L['swim'])[0])
want('fart under water',heard(18),13); g=heard(16); want('stroke under water',g,15); print('ok  ' if 1 not in g else 'MISS','no bark under water',g); shot('o3')
