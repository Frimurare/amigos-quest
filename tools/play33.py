# run by vicemon.py on the emulator machine: the sauna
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
C={m.group(1):int(m.group(2),16) for m in (re.match(r'\s*(\S+)\s*=\s*\$([0-9a-fA-F]+)',l) for l in open('/tmp/amigo/cellar.txt')) if m}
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
def calm():                      # put the animals of the laundry room away
    v.poke(C['os'],[1,1]); v.poke(C['ot']+1,[255]); P('acool',255); v.poke(C['mt'],[255])
level(16); H=lambda:O1('heat')
def hurt(t):
    global KEEP
    KEEP=False; r=until(lambda:st()['h']<3,t); KEEP=True; return r
def rate(x,y,t=2.0):
    safe(); place(x,y); time.sleep(.2); P('heat',40); P('heatf',0); time.sleep(t); return H()-40
print('heat in two seconds: floor',rate(280,163),'middle bench',rate(90,99),'top bench',rate(10,59),st())
# --- the slats
P('heat',20); v.poke(0x17,[3]); v.poke(0x16,[0]); place(90,99); time.sleep(1.1); shot('s1'); ok(hurt(3),'burnt paws on the bench',st()['h'])
# --- the foot
safe(); P('heat',20); P('fs',0,0,0); place(64,99); ok(until(lambda:O1('fs')==1,2),'toes'); time.sleep(.1); shot('s2'); ok(until(lambda:O1('push')>0,2),'kick'); shot('s3'); time.sleep(1.5); print('landed',st())
safe(); P('heat',20); place(100,99); time.sleep(.3); v.poke(0x48,[0]); v.joy(18); time.sleep(.1); v.joy(0); ok(until(lambda:O1('fs')==3,2),'fart: the foot is gone, heat',H()); shot('s4')
# --- the bucket
P('heat',200); safe(); place(152,130); ok(until(lambda:O1('spl')>0,2),'dip',H(),O1('wet')); time.sleep(.15); shot('s5'); time.sleep(.9); s=st(); ok(s['y']==163,'and falls to the floor, not in again',s)
for k in range(5):
    P('heat',200); P('wet',0); safe(); v.joy(1); time.sleep(.15); v.joy(0); ok(until(lambda:O1('spl')>0,2) and H()<3 and O1('wet')>200,'dip number',k+2,H(),O1('wet')); time.sleep(1)
P('wet',0); time.sleep(.3)
for k in range(3): shot('w%d'%k); time.sleep(.13)
# --- steam
P('wet',250); safe(); place(180,163); time.sleep(.3); v.poke(0x48,[0]); v.joy(16); time.sleep(.1); v.joy(0); ok(until(lambda:O1('sst')>0,1),'steam, heat',H()); time.sleep(.3); shot('s6')
place(208,110); v.joy(0); time.sleep(1.4); s=st(); shot('s7'); ok(s['y']<36,'lifted',s); v.joy(8); time.sleep(.75); v.joy(0); time.sleep(.6); s=st(); ok(s['y']==35,'on the right shelf',s); until(lambda:O1('sst')==0,6); time.sleep(.1); shot('s8')
# --- too hot
v.poke(0x17,[3]); place(280,163); P('heat',250); v.poke(0x16,[0]); time.sleep(.3); shot('s9'); ok(hurt(4),'too hot',st()['h'],H())
# --- the stove burns
P('heat',20); v.poke(0x17,[3]); place(208,100); v.poke(0x16,[0]); ok(hurt(2),'the stove burns',st())
P('heat',20); P('wet',200); P('sst',0); safe(); place(208,100); ok(until(lambda:O1('sst')>0,1),'a wet dog on the stove: steam without barking',O1('ouch')); time.sleep(1.2); s=st(); ok(s['y']<36,'lifted',s); shot('s12'); until(lambda:O1('sst')==0,8)
# --- the whole room on foot, from the start
level(16); P('heat',0); safe(); print(st())
go(290); time.sleep(.2); P('heat',0); go(176) ; time.sleep(.1)
go(130) ; J('low bench',118,131); J('middle bench',84,99); P('heat',0); go(20); time.sleep(.4); print(st(),'foot',O('fs'))
for _ in range(3):
    if st()['y']!=99: go(130) if st()['y']==163 else None; J('low bench',118,131); J('middle bench',84,99)
    P('fs',3,200,0); safe(); go(24)
    if st()['left']<=4: break
P('heat',0); P('fs',3,200,0); go(40); J('top bench',16,59); print(st()); go(6); time.sleep(.2); P('heat',0); s=st(); x0=s['x']; go(44); jump(150); print('jump from the top bench towards the shelf ends at',st())
P('heat',0); safe(); go(126); print('bucket jump'); s=st(); v.joy(9); time.sleep(.2); wait(lambda s:s['x']>=152,3); v.joy(0); ok(until(lambda:O1('wet')>0,2),'into the bucket'); time.sleep(.9); safe(); print(st())
def shelf(side):
    if O1('wet')==0: P('wet',250)
    go(176); v.poke(0x48,[0]); v.joy(16); time.sleep(.1); v.joy(0); time.sleep(.2); print('steam',O1('sst'),'heat',H()); P('heat',0); v.joy(9); wait(lambda s:s['x']>=206,3); v.joy(0); wait(lambda s:s['y']<=22,4); v.joy(side); wait(lambda s:s['g']!=0,3); time.sleep(.2); v.joy(0); s=st(); ok(s['y']==35,'shelf',s); time.sleep(.2); return s
safe(); s=shelf(8); go(262); time.sleep(.3); print('left',st()['left']); until(lambda:O1('sst')==0,6); safe(); v.joy(4); wait(lambda s:s['y']==163,4); v.joy(0); P('heat',0)
s=shelf(4); go(160); time.sleep(.3); print('left',st()['left'],'taken',list(v.peek(L['taken'],6)),'won',st()['won']); shot('s10')
v.joy(0); time.sleep(1); v.joy(16); time.sleep(.2); v.joy(0); s=wait(lambda s:v.peek(0x4d)[0]==17 and s['won']==0 and s['x']==216,40); time.sleep(2.5); ok(v.peek(0x4d)[0]==17 and v.peek(L['ovlon'])[0]!=0,'on to the conservatory, kind',kind(),st()); shot('s11')
