# run by vicemon.py on the emulator machine: the living room at night, lives and a new game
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
level(LV); KEEP=False; quiet(); lv=v.peek(L['lives'])[0]; v.poke(0x17,[1]); P('inside',1); v.poke(C['skt'],[200]*4); place(60,163); time.sleep(.1); rob(120,2,3); v.poke(0x16,[0]); ok(until(lambda:v.peek(L['lives'])[0]==lv-1,6),'a life less',st()); time.sleep(1)
ok(until(lambda:st()['h']==3 and v.peek(0xd011)[0]&0x10 and O1('inside')==3,30),'the room again',st(),O('skt',0,4)); time.sleep(1); shot('j1'); s=st(); ok(s['left']==8 and O('skt',0,4)==[0]*4 and O1('rs') in (0,1),'everything as before',s)
v.poke(L['lives'],[1]); v.poke(0x17,[1]); quiet(); place(60,163); time.sleep(.1); rob(120,2,3); v.poke(0x16,[0]); time.sleep(6); shot('j2'); v.totitle(L); s=wait(lambda s:v.peek(0x4d)[0]==1 and s['h']==3 and s['left']==5,60); time.sleep(2); ok(s['h']==3 and v.peek(0x4d)[0]==1 and v.peek(L['lives'])[0]==5,'a new game in the kitchen',s); shot('j3')
print('end',st())
