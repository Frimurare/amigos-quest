# run by vicemon.py on the emulator machine: the drum of the washing machine, and the way through the laundry room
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
level(15); calm(); safe()
place(36,163); time.sleep(.3); v.poke(C['wst'],[0,110]); v.joy(1); ok(until(lambda:kind()==10,3),'in the drum'); v.joy(0); t=time.time(); time.sleep(.4); shot('d1'); print('lives',v.peek(L['lives'])[0],st())
for q in range(6):                    # ride on a lifter
    y=[]; 
    if until(lambda:(y.append(list(v.peek(C['ly'],3))) or any(100<b<150 for b in y[-1])),2):
        k=[i for i,b in enumerate(y[-1]) if 100<b<150][0]; v.poke(0x0e,[0,1]); place(O1('lx',k)-3,O1('ly',k)-27)
    if until(lambda:O1('rid')>0,.8): break
ok(O1('rid')>0,'stands on a lifter'); p=[(st()['x'],st()['y'],O1('rid')) for _ in range(8) if time.sleep(.12) is None]; print('rides',p); shot('dr')
a=sc(); R=[]
for i in range(30):
    if O1('csec')==255: break
    s=st(); r=O1('rid'); R.append((s['x'],s['y'],s['g'],r)); v.joy([8,9,0,1,4,5][i%6]); time.sleep(.27)
    if i in (4,12,20): shot('d%d'%(2+i//8))
v.joy(0); print(R); print('time is up after',round(time.time()-t,1),'s, things',O1('nth'),'score',a,'->',sc(),'ridden',any(r[3] for r in R))
time.sleep(.5); shot('d5'); ok(until(lambda:kind()==8,5),'thrown out'); time.sleep(.1); print(st()); time.sleep(.3); shot('d6'); time.sleep(1); print(st(),'hearts',st()['h'])
calm(); safe(); place(36,163); time.sleep(.3); v.poke(C['wst'],[0,110]); jump(); time.sleep(.4); ok(kind()==8,'no second time'); shot('d7')
# --- the whole room on foot: up on the right side, over the pipe, to the tower
def all15():
    calm(); safe(); place(200,163); time.sleep(.3); go(285); J('washbasin',285,115); go(262); J('shelf',222,75); go(216); J('pipe',240,27); calm()
    go(288); time.sleep(.2); go(112); time.sleep(.2); v.poke(C['wst'],[0,110]); J('tower',62,43); safe(); go(66); jump(24); s=st(); ok(s['y']==43 and s['x']<34,'behind the basket',s); v.poke(C['wst'],[0,110]); calm()
    v.joy(8); ok(until(lambda:O1('os',4)==1,4),'basket falls'); v.joy(0); go(40); v.joy(9); time.sleep(.1); v.joy(8); until(lambda:st()['x']>88,3); v.joy(0); time.sleep(.6); print('now',st())
all15(); print('taken',list(v.peek(L['taken'],6)),'left',st()['left']); shot('d8')
# --- lost a life in here: everything is back
v.poke(0x17,[1]); v.poke(L['lives'],[3]); P('acool',1); v.poke(0x16,[0]); P('ouch',0); l0=v.peek(L['lives'])[0]
v.poke(C['os']+1,[1]); s=st(); v.poke(C['ox']+1,[s['x']&255]); v.poke(C['oxh']+1,[s['x']>>8]); place(s['x'],163)
KEEP=False; ok(until(lambda:v.peek(L['lives'])[0]==l0-1,6),'life lost'); time.sleep(4); s=st(); ok(kind()==8 and s['left']==7 and s['x']==110,'room is new again',s); shot('d9')
print('ok  ' if v.peek(L['bfound']+1)[0]==10 else 'MISS','the bonus level is counted',list(v.peek(L['bfound'],4)))
