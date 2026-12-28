# run by vicemon.py on the emulator machine: the living room at night, the robot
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
C={m.group(1):int(m.group(2),16) for m in (re.match(r'\s*(\S+)\s*=\s*\$([0-9a-fA-F]+)',l) for l in open('/tmp/amigo/rob.txt')) if m}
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
LV=23; ROB=2; THG=3
rx=lambda: O1('ox',2)+256*O1('oxh',2)
def rob(x,d,state=1,t=0,*more): v.pokes((C['ox']+2,[x&255]),(C['oxh']+2,[x>>8]),(C['od']+2,[d]),(C['rs'],[state]),(C['rst'],[t]),*more)
def quiet(): v.poke(C['os'],[0,0]); v.poke(C['dt'],[255,255])
level(LV); shot('a0'); s=st(); ok(s['left']==8 and kind()==19 and O1('inside')==3,'starts',s)
KEEP=True; r=[]; ds=set(); e=time.time()+16; f=set()
while time.time()<e: r.append((O1('rs'),rx(),O1('od',2))); ds|=set(O('os',0,2)); f.add(O1('face')); v.poke(0x16,[250]); time.sleep(.1)
print(r[::10],'dust',ds,'faces',f); ok(min(q[1] for q in r)<=40 and any(q[2]==0 and q[0]==1 for q in r),'to and fro'); ok({1,2}<=ds,'dust rats have come'); ok({0,60,240}<=f,'asleep, happy, hint'); shot('a1')
# sees him on the floor: red, charges, hits the wall
KEEP=False; quiet(); v.poke(0x17,[3]); place(60,163); time.sleep(.1); rob(160,2); v.poke(0x16,[0]); ok(until(lambda:O1('rs')==2,2),'has seen him',O1('rs')); time.sleep(.2); shot('b1'); ok(until(lambda:O1('rs')==3,2),'charges'); time.sleep(.2); shot('b2'); ok(until(lambda:st()['h']==2,3),'runs into him',st()); ok(until(lambda:O1('rs')==5,4),'hits the wall',rx()); shot('b3'); ok(until(lambda:O1('rs')==1,3) and O1('od',2)==0,'turns')
# jump over it when it charges
v.poke(0x17,[3]); place(60,163); time.sleep(.1); rob(170,2,3); v.poke(0x16,[0]); until(lambda:rx()<112,3); v.joy(1); time.sleep(.45); v.joy(0); time.sleep(.6); print('jumped',st(),rx(),O1('riding')); ok(st()['h']==3,'over it or on it')
# ride, and thrown off
KEEP=True; quiet(); place(200,163); v.poke(0x16,[250]); rob(120,0,1); until(lambda:rx()>158,3); v.joy(1); time.sleep(.1); v.joy(0); ok(until(lambda:O1('riding')==1,2),'lands on it',st(),rx()); time.sleep(.6); s=st(); ok(s['y']==151 and s['x']>205,'rides along',s,rx()); shot('c1'); ys=[]; e=time.time()+4
while time.time()<e: ys.append(st()['y'])
ok(min(ys)<70,'thrown up',min(ys)); shot('c2')
# a bark turns it, the cloud chases it away
quiet(); v.poke(0x14,[0,0]); place(100,163); time.sleep(.2); KEEP=True; v.poke(0x16,[250]); rob(180,2); v.joy(16); time.sleep(.12); v.joy(0); ok(until(lambda:O1('od',2)==0,1),'the bark turns it',O1('rs'),O1('od',2))
rob(150,2); v.pokes((0x44,[50]),(0x45,[150,0]),(0x47,[163])); ok(until(lambda:O1('rs')==3 and O1('od',2)==0,1),'runs from the cloud',O1('rs'))
# every sock: push it down, the robot chokes, jump on it, a bone
def sock(k,x,y,n):
    KEEP=True; quiet(); v.poke(C['skt'],[0 if i==k else 200 for i in range(4)]); place(x-26,y); v.poke(0x10,[1]); time.sleep(.2); rob(20,0,1,0); v.joy(8); a=until(lambda:O1('tk')==1,2); v.joy(0); ok(a,'sock %d falls'%k,st()); time.sleep(.15); shot('d%d'%k)
    ok(until(lambda:O1('rs')==4,8),'chokes',rx()); time.sleep(.3); shot('e%d'%k); v.pokes((C['ox']+2,[200]),(C['oxh']+2,[0])); x=200; v.poke(C['rst'],[200]); place(x+12,136); v.poke(0x10,[0]); ok(until(lambda:O1('tk')==3,2),'a bone',O1('inside')); time.sleep(.2); shot('f%d'%k); ok(until(lambda:O1('tk')==0 or O1('tk')==4,4),'caught or on the floor',O1('tk'),st())
    if O1('tk')==4: rob(20 if rx()>150 else 250,0 if rx()>150 else 2,5,200); place(O1('ox',3)+256*O1('oxh',3),163); until(lambda:O1('tk')==0,2)
    left0=0; s=st(); ok( O1('inside')==n-5,'one less',s,O1('inside'),sc()); print('bones on the television',v.peek(0x4800+14*40+30,6).hex())
P('inside',3)
sock(0,54,75,7); sock(1,110,59,6)
# a bone it finds again goes down again
quiet(); place(200,20); rob(60,0,1); v.pokes((C['tk'],[4]),(C['tt'],[0]),(C['ox']+3,[120]),(C['oxh']+3,[0]),(C['oy']+3,[163])); ok(until(lambda:O1('inside')==2 and O1('tk')==0,4),'eats the bone again',O1('inside')); P('inside',1)
sock(3,280,43,5); ok(until(lambda:O1('rs')==6,2),'goes home'); shot('g1'); ok(until(lambda:O1('rs')==0 and O1('face')==0,8),'sleeps',rx()); shot('g2')
# dust rats: bite, stomp, bark, cloud
def du(x,y,s,t,*more): v.pokes((C['os'],[s,0]),(C['ot'],[t]),(C['ox'],[x&255]),(C['oxh'],[x>>8]),(C['oy'],[y]),(C['ovl'],[0]),(C['ovf'],[0]),*more)
KEEP=False; place(180,83); v.poke(0x17,[3]); time.sleep(.2); v.poke(0x16,[0]); du(186,83,2,90); ok(until(lambda:st()['h']==2,2),'bitten',st())
v.poke(0x16,[250]); du(180,83,2,90,(0x0a,[180,0]),(0x0d,[55]),(0x10,[0])); ok(until(lambda:O1('os')==4,2),'stomped',sc()); shot('h1')
place(180,83); time.sleep(.3); v.poke(0x11,[0]); du(215,83,2,90); v.joy(16); time.sleep(.12); v.joy(0); ok(until(lambda:O1('os')==3,1),'blown away',O('os',0,2)); du(200,83,2,90,(0x44,[50]),(0x45,[200,0]),(0x47,[83])); ok(until(lambda:O1('os')==4,1),'the cloud')
# the way up: from the sofa and the table
KEEP=True; quiet(); place(200,131); time.sleep(.2); J('the lower branch',185,83); J('the upper branch',185,35); go(204); jump(246); print('television',st()); ok(st()['y']==43,'on the television')
# the ordinary things, then won and on to the last level
T=v.peek(L['taken'],5); print('taken',list(T),st())
for i in range(5):
    if not v.peek(L['taken']+i)[0]: x=v.peek(0x3700+24+i)[0]; y=v.peek(0x3700+30+i)[0]; quiet(); place(x*2-12,y-10); v.poke(0x10,[0]); time.sleep(.4)
s=st(); ok(s['won']==1,'won',s); time.sleep(1); shot('i1'); until(lambda:st()['g'],4); v.joy(16); time.sleep(.2); v.joy(0); s=wait(lambda s:v.peek(0x4d)[0]==24 and s['won']==0 and s['x']==192,40); time.sleep(2); ok(v.peek(0x4d)[0]==24 and v.peek(L['ovlon'])[0]==1,'the next level',s); shot('i2')
print('end',st(),sc())
