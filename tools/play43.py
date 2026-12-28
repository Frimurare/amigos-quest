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

level(22); shot('a0'); s=st(); ok(s['left']==5 and kind()==18,'starts',s); KEEP=True; r=[]
b=lambda: (O1('bs'),O1('ox',4)+256*O1('oxh',4),O1('oy',4),O1('od',4),O1('bt'),O1('bhp'))
e=time.time()+30; seen=set(); place(150,100)
while time.time()<e:
    q=b(); r.append(q); P('air',250); v.poke(0x16,[250])
    if q[0] not in seen: seen.add(q[0]); shot('s%d'%q[0])
    s=st()
    if s['y']>120: v.joy(16); time.sleep(.05); v.joy(0)
    time.sleep(.05)
print(r[::12]); print('states',seen); ok({0,1,2,4}<=seen,'stalks, aims, strikes, goes back')
level(22)
# stuck in the wall: hit it
for k in range(3):
    KEEP=False; P('air',250); place(20,60); v.pokes((C['ox']+4,[230]),(C['oxh']+4,[0]),(C['oy']+4,[90]),(C['od']+4,[0]),(C['bs'],[2]),(C['bt'],[30]),(C['os']+4,[1])); ok(until(lambda:O1('bs')==3,2),'stuck',b()); time.sleep(.5); shot('t%d'%k); h=O1('bhp')
    if k==1: v.poke(0x16,[0]); place(238,90)
    else: place(250,70); v.poke(0x44,[0]); v.pokes((0x44,[50]),(0x45,[245,0]),(0x47,[88]))
    ok(until(lambda:O1('bhp')==h-1,2),'hit',b(),sc()); time.sleep(.2); shot('u%d'%k); time.sleep(1.5); print(b())
ok(until(lambda:O1('os',4)==0,8),'dead',b(),st(),sc()); shot('v1')
# harpoon hurts
level(22); KEEP=False; v.poke(0x17,[3]); place(120,90); v.pokes((0x16,[0]),(C['ox']+4,[180]),(C['oxh']+4,[0]),(C['oy']+4,[90]),(C['od']+4,[2]),(C['bs'],[2]),(C['bt'],[30])); ok(until(lambda:st()['h']==2,2),'the harpoon hurts',st())
# all bones, then the last hit: won, on to the last level
KEEP=True
for i in range(4): x=v.peek(0x3700+24+i)[0]; y=v.peek(0x3700+30+i)[0]; place(x*2-12,y-10); P('air',250); time.sleep(.3)
print(st()); P('bhp',1); place(20,60); v.pokes((C['ox']+4,[230]),(C['oxh']+4,[0]),(C['oy']+4,[90]),(C['od']+4,[0]),(C['bs'],[3]),(C['bt'],[150])); v.pokes((0x44,[50]),(0x45,[245,0]),(0x47,[88])); ok(until(lambda:st()['won']==1,8),'won',st(),b()); time.sleep(1); shot('w1'); v.joy(16); time.sleep(.2); v.joy(0); s=wait(lambda s:v.peek(0x4d)[0]==23 and s['won']==0 and s['x']==110,40); time.sleep(2); ok(v.peek(0x4d)[0]==23 and v.peek(L['ovlon'])[0]==1,'on to the living room at night',st(),'colour',v.peek(0xd027)[0]&15); shot('w2'); print('end',st(),sc())
