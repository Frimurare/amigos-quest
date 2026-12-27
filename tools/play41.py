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

def calm():                      # no worms, the cleaner far away, plenty of air
    P('rt',255); v.poke(C['os'],[0]*4); P('air',250)
level(20); shot('a0'); s=st(); ok(s['left']>=10 and kind()==16,'starts',s,'to come',O1('tocome')); KEEP=True; r=[]; sh=[]
for k in range(100):
    r.append((arr('os'),arr('ox'),arr('oy'),O1('air'))); sh.append((arr('sc_',4),arr('sr_',4),arr('sa_',4))); v.poke(0x16,[250]); P('air',250); time.sleep(.1)
    if k in (30,60): shot('a%d'%(k//30))
print(r[::12]); print('shrimps',sh[::12]); ok(max(sum(o==1 for o in q[0][:4]) for q in r)>=1,'a worm comes'); ok(len({q[1][4] for q in r})>20,'the cleaner goes round'); ok(len({tuple(q[0]) for q in sh})>3,'the shrimps walk')
# a worm in the cloud splits, the small ones die
v.pokes((C['tocome'],[2]),(C['os'],[1,0,0,0]),(C['ot'],[0]*4),(C['ox'],[150]),(C['oxh'],[0]),(C['oy'],[100]),(C['rt'],[255]),(C['ox']+4,[230]),(C['oy']+4,[50])); place(166,100); fart(0); ok(until(lambda:arr('os',4).count(2)==2,2),'two of one',arr('os'),st(),sc()); shot('b1'); n=st()['left']
time.sleep(1); x=arr('ox',4); y=arr('oy',4); print(x,y)
for i in (0,3):
    if O1('os',i)==2: v.pokes((C['ot']+i,[0]),(C['ox']+i,[100]),(C['oxh']+i,[0]),(C['oy']+i,[100]),(0x44,[50]),(0x45,[100,0]),(0x47,[100])); time.sleep(.2)
ok(st()['left']==n-2,'both gone',n,st()['left'],arr('os'),sc()); shot('b2')
# worm bites
KEEP=False; calm(); v.poke(0x17,[3]); place(150,90); v.pokes((0x16,[0]),(C['os'],[1,0,0,0]),(C['ot'],[0]*4),(C['ox'],[152]),(C['oxh'],[0]),(C['oy'],[92])); ok(until(lambda:st()['h']==2,2),'a worm bites',st())
# the cleaner pushes, and squashes a worm
KEEP=True; calm(); v.pokes((C['ox']+4,[100]),(C['oy']+4,[44]),(C['cdir'],[0])); place(136,50); x=st()['x']
for _ in range(20): v.pokes((0x0d,[50]),(0x0e,[0,0])); time.sleep(.05)
shot('c1'); ok(st()['x']>x+8,'the cleaner pushes',x,st())
place(40,140); v.pokes((C['os'],[2,0,0,0]),(C['ot'],[0]*4),(C['ox'],[O1('ox',4)+20]),(C['oxh'],[0]),(C['oy'],[56])); ok(until(lambda:O1('os')==3 or O1('os')==0,2),'and squashes a small worm')
# a shrimp dashes away; one is eaten
calm(); a=arr('sc_',4); i=2; c,w=O1('sc_',i),O1('sr_',i); v.poke(C['sw_']+i,[0]); place(c*8-20,w*8-6); time.sleep(.8); print('shrimp',i,(c,w),'->',(O1('sc_',i),O1('sr_',i))); ok((c,w)!=(O1('sc_',i),O1('sr_',i)),'dashes away'); shot('d1')
place(20,60); time.sleep(.5); c,w=O1('sc_',i),O1('sr_',i); v.poke(C['sw_']+i,[10]); v.poke(C['sj_']+i,[0]); v.pokes((C['os'],[1,0,0,0]),(C['ot'],[200,0,0,0]),(C['ox'],[c*8&255]),(C['oxh'],[c*8>>8]),(C['oy'],[w*8-6])); ok(until(lambda:O1('sa_',i)==0,2),'eaten',arr('sa_',4))
# air
KEEP=False; calm(); v.poke(0x17,[3]); place(100,120); P('air',250); v.poke(0x16,[0]); t=time.time(); a=O1('air'); time.sleep(2); print('air',a,O1('air')); P('air',30); time.sleep(.2); shot('e1'); v.poke(C['os'],[0]*4); P('rt',255); ok(until(lambda:st()['h']==2,6),'out of air',O1('air')); v.poke(0x17,[3]); v.poke(0x16,[250]); place(32,60); ok(until(lambda:O1('air')>100,3),'new air in the bubbles',O1('air')); P('air',100); place(100,36); ok(until(lambda:v.pokes((0x0d,[36]),(0x0e,[0,0])) or O1('air')>180,3),'and at the surface',O1('air'))
# all done: the mouth of the cave opens, the shrimps pay
KEEP=True; calm(); P('tocome',0); T=[i for i in range(5) if not v.peek(L['taken']+i)[0]]; print('not taken',T); 
for i in T[:-1]: place(v.peek(0x3700+24+i)[0]*2-12,v.peek(0x3700+30+i)[0]-10); time.sleep(.3)
v.poke(0x1e,[1]); i=T[-1]; x=v.peek(0x3700+24+i)[0]; y=v.peek(0x3700+30+i)[0]; b=sc(); place(x*2-12,y-10); ok(until(lambda:v.peek(L['open'])[0]==1,2),'open',st()); time.sleep(.5); print(b,'->',sc(),'shrimps',arr('sa_',4)); shot('f1'); place(250,140); v.joy(8); ok(until(lambda:v.peek(0x4d)[0]==21,6),'into the cave',st()); v.joy(0); time.sleep(3); shot('f2'); print('end',st(),kind(),sc())
