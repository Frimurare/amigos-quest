# run by vicemon.py on the emulator machine: the bedroom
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
C={m.group(1):int(m.group(2),16) for m in (re.match(r'\s*(\S+)\s*=\s*\$([0-9a-fA-F]+)',l) for l in open('/tmp/amigo/bed.txt')) if m}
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
def reset():                     # quiet, nothing flies
    P('noise',0); v.poke(C['os'],[0,0,0]); v.poke(C['mcool'],[255,255]); v.poke(C['ot']+2,[255]); P('tfr',150); P('tmin',5)
noise=lambda: O1('noise')
level(17); shot('a1'); print('kind',kind(),'doors',O('dst',0,8),'duvet',O('hv',0,11)); time.sleep(3); shot('a2'); time.sleep(2); shot('a3'); print('noise when still',noise())
# noise: what costs what
reset(); place(216,163); time.sleep(.3); jump(); a=noise(); reset(); print('jump on the rug',a)
place(156,163); time.sleep(.2); reset(); jump(); a=noise(); ok(a>40,'jump on the floor',a)
reset(); v.joy(16); time.sleep(.15); v.joy(0); time.sleep(.2); a=noise(); ok(a>80,'bark',a)
reset(); place(145,163); time.sleep(.3); reset(); go(180); a=noise(); ok(a>20,'loose board',a); reset()
# the bed: walks over the hills
place(138,60); time.sleep(.8); s=st(); print('on the bed',s,noise()); reset(); P('wt',200); y=[]
v.joy(4)
for k in range(14): time.sleep(.06); s=st(); y.append((s['x'],s['y'],s['g']))
v.joy(0); print('over the hills',y); shot('b1')
# the wave: stand still
reset(); place(110,90); time.sleep(.5); P('wt',6); y=[]
for k in range(26):
    time.sleep(.08); s=st(); y.append((s['x'],s['y'],s['g'],O1('wx')))
    if k in (8,12,16): shot('b%d'%(k//4))
print('wave takes him',y,'noise',noise())
# the wave: jump
reset(); place(110,90); time.sleep(.5); P('wt',6); until(lambda:O1('wst')==1 and O1('wx')>=50,4); v.joy(1); top=255
for k in range(12): time.sleep(.05); top=min(top,st()['y'])
v.joy(0); ok(top<40 or kind()==12,'jump on the crest: up to',top); shot('b5'); time.sleep(.5); print('kind',kind())
P('used',1); until(lambda:kind()==11,12); time.sleep(1)
reset(); 
for k in range(3): shot('c%d'%k); time.sleep(1.1); print('doors',O('dst',0,8))
def opened(d,t=12): return until(lambda:O1('dst',d)==2 and O1('dt',d)>18,t)
opened(1); place(196,40); time.sleep(.5); s=st(); ok(s['y']==51 and s['x']==196,'stands in door 1',s); time.sleep(.2); print('bones',O('dbone',0,8),'left',st()['left'],'score',sc()); shot('c4')
until(lambda:O1('trap')>0,8); shot('c5'); print('shut in',O1('trap'),st()); until(lambda:O1('trap')==0,5); time.sleep(.3); s=st(); ok(s['y']==51,'out again',s); shot('c6')
opened(6); place(228,80); time.sleep(.5); s=st(); ok(s['y']==83,'stands in lower door',s,O('dbone',0,8)); shot('c7')
print('end',st(),sc())
