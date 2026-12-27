# run by vicemon.py on the emulator machine: the shrimp tank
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
C={m.group(1):int(m.group(2),16) for m in (re.match(r'\s*(\S+)\s*=\s*\$([0-9a-fA-F]+)',l) for l in open('/tmp/amigo/aqua.txt')) if m}
O=lambda n,k=0,m=1: list(v.peek(C[n]+k,m))
O1=lambda n,k=0: v.peek(C[n]+k)[0]
P=lambda n,*b: v.poke(C[n],list(b))
sc=lambda: ''.join(str(c-27) for c in v.peek(0x4800+14,6))
kind=lambda: v.peek(0x3769)[0]
def ok(c,name,*a): print('ok  ' if c else 'MISS',name,*a,flush=True); return c
def safe(n=250): v.poke(0x16,[n])
KEEP=True
def until(f,t=10):               # KEEP: cannot be hurt meanwhile
    e=time.time()+t*1.6; k=0
    while time.time()<e:
        if f(): return True
        k+=1
        if KEEP and k%8==0: v.poke(0x16,[250])
        time.sleep(.01)
    return False
def J(name,x,y):                 # jump to x, tell if we ended at height y
    safe(); jump(x); time.sleep(.3); s=st(); return ok(s['y']==y,'jump to '+name,s['x'],s['y'],'want',y,'left',s['left'])

def fart(d=0): v.poke(0x11,[d]); v.poke(0x48,[0]); v.poke(0x49,[0]); v.joy(18); time.sleep(.12); v.joy(0)
def arr(n,k=6): return O(n,0,k)

level(21); shot('a0'); s=st(); ok(s['left']==11 and kind()==17,'starts',s); KEEP=True
def dark(): d=v.peek(0x4800+120,880); k0,k1=O1('cdk0_c'),O1('cdk1_c'); return sum(c in (k0,k1) for c in d)
def full(): P('air',250)
d=dark(); print('dark cells',d); time.sleep(.5)
LX,LY=O('lmp_x',0,5),O('lmp_y',0,5)
# swims along: what he passes stays visible
v.joy(8); time.sleep(1); v.joy(0); ok(dark()<d,'it gets lighter',d,dark()); shot('a1')
for i in range(5):
    full(); d=dark(); place(LX[i]*8-4,LY[i]*8-6); v.poke(0x16,[250]); ok(until(lambda:O1('lit',i)==1,2),'lamp',i); time.sleep(.6); print(d,'->',dark(),st()['left'],sc()); shot('b%d'%i)
ok(st()['left']<=6,'five lamps',st())
# hydra
KEEP=False; full(); HX,HY=O('hyd_x',0,4),O('hyd_y',0,4); v.poke(0x17,[3]); r=set(); P('os',0,0); place(HX[0]*8-4,HY[0]*8-22)
for _ in range(60): v.poke(0x16,[250]); r.add(O1('hs_')); time.sleep(.1)
ok(r=={0,1,2},'the hydra moves',r); v.poke(C['ht_'],[200]); place(HX[0]*8-4,HY[0]*8-14); time.sleep(.1); shot('c1'); v.poke(0x16,[0]); v.poke(C['ht_'],[180]); ok(until(lambda:st()['h']==2,2),'it burns',st())
v.poke(0x16,[250]); v.poke(C['ht_'],[180]); place(HX[0]*8+8,HY[0]*8-6); fart(0); time.sleep(.1); ok(O1('ht_')<60,'the cloud shuts it',O1('ht_'))
# cyclopes
full(); v.poke(0x17,[3]); place(210,70); P('os',1,0); P('ox',210); P('oxh',0); P('oy',104); r=[]
KEEP=True
for _ in range(50): r.append((O1('ox'),O1('oy'))); v.poke(0x16,[250]); time.sleep(.08)
ok(len(set(r))>5,'the cyclops swims',r[::5]); shot('d1'); KEEP=False; v.poke(0x16,[0]); x,y=O1('ox'),O1('oy'); place(x,y); ok(until(lambda:st()['h']==2,2),'stings',st()); n=st()['left']; v.pokes((0x44,[50]),(0x45,[O1('ox'),0]),(0x47,[O1('oy')]),(0x16,[250])); time.sleep(.2); ok(O1('os')==3 and st()['left']==n-1,'and dies in the cloud',O1('os'),st())
# rest
KEEP=True; P('os',0,0); full(); 
for i in range(4):
    if not v.peek(L['taken']+i)[0]: x=v.peek(0x3700+24+i)[0]; y=v.peek(0x3700+30+i)[0]; place(x*2-12,y-10); time.sleep(.3); print('bone',i,st()['left'])
v.poke(0x1e,[1]); P('lit',0); place(LX[0]*8-4,LY[0]*8-6); ok(until(lambda:v.peek(L['open'])[0]==1,3),'open',st()); time.sleep(1.5); full(); shot('e1'); print('dark',dark()); place(270,36); v.poke(0x16,[250]); v.joy(8); ok(until(lambda:v.peek(0x4d)[0]==22,6),'into the lair',st()); v.joy(0); time.sleep(3); shot('e2')
# a life lost in the dark: dark again
level(21); v.poke(0x17,[1]); a=v.peek(L['lives'])[0]; place(100,130); P('air',0); v.poke(0x16,[0]); ok(until(lambda:v.peek(L['lives'])[0]==a-1,5),'drowned'); time.sleep(3); shot('g1'); print(dark(),st(),'air',O1('air')); print('end',sc())
