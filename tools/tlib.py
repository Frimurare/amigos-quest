"""What the tests of the last levels share, put before them by tools/vice.sh when they say #lib"""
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


def place(x,y): v.pokes((0x0a,[x&255,x>>8]),(0x0d,[y]))
def level(n):
    v.poke(0x4d,[n-1]); v.poke(0x1c,[1]); time.sleep(.4); v.joy(16); time.sleep(.15); v.joy(0)
    e=time.time()+40
    while time.time()<e and not (v.peek(0x4d)[0]==n and st()['won']==0 and v.peek(0xd011)[0]&0x10): time.sleep(.1)
    time.sleep(2.5); print('LEVEL',v.peek(0x4d)[0],st(),flush=True)
C={}
def use(n): C.clear(); C.update({m.group(1):int(m.group(2),16) for m in (re.match(r'\s*(\S+)\s*=\s*\$([0-9a-fA-F]+)',l) for l in open(f'/tmp/amigo/{n}.txt')) if m})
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
def XS(k,x): v.pokes((C['ox']+k,[x&255]),(C['oxh']+k,[x>>8]))
def fire(t=.12): v.joy(16); time.sleep(t); v.joy(0)
def cloud(x,y): v.pokes((0x44,[50]),(0x45,[x&255,x>>8]),(0x47,[y]))
def take(n=5):                   # the ordinary things, by hand
    for i in range(n):
        if not v.peek(L['taken']+i)[0]: x=v.peek(0x3700+24+i)[0]; y=v.peek(0x3700+30+i)[0]; v.poke(0x16,[250]); place(x*2-12,min(y-10,163)); v.poke(0x10,[0]); time.sleep(.4)
def onward(n,x,what='on to the next level'):
    ok(st()['won']==1,'won',st()); time.sleep(1); shot('won'); until(lambda:st()['g'],4); fire(.2); s=wait(lambda s:v.peek(0x4d)[0]==n and s['won']==0 and s['x']==x,40); time.sleep(2); ok(v.peek(0x4d)[0]==n,what,st()); shot('next')
def newgame(hurt,lvl,left):       # a lost life, then game over and a new game
    global KEEP
    KEEP=False; lv=v.peek(L['lives'])[0]; v.poke(0x17,[1]); hurt(); ok(until(lambda:v.peek(L['lives'])[0]==lv-1,8),'a life less',st()); time.sleep(1)
    ok(until(lambda:st()['h']==3 and v.peek(0xd011)[0]&0x10 and st()['left']==left,30),'the room again',st()); time.sleep(1.5); shot('again')
    v.poke(L['lives'],[1]); v.poke(0x17,[1]); hurt(); time.sleep(7); v.totitle(L); s=wait(lambda s:v.peek(0x4d)[0]==1 and s['h']==3 and s['left']==5,60); time.sleep(2); ok(s['h']==3 and v.peek(0x4d)[0]==1 and v.peek(L['lives'])[0]==3,'a new game in the kitchen',s)
