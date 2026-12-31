# run by vicemon.py, the bedroom and the living room: every bonus room once in a game, also after a lost life (Ulf 2026-12-31)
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
    time.sleep(1.5); v.poke(0x4d,[n-1]); v.poke(0x1c,[1]); e=time.time()+60; k=0
    while time.time()<e and not (v.peek(0x4d)[0]==n and st()['won']==0 and v.peek(0xd011)[0]&0x10):
        k+=1
        if k%12==4 and v.peek(0x4d)[0]==n-1: v.joy(16); time.sleep(.15); v.joy(0)
        time.sleep(.1)
    time.sleep(2.5); print('LEVEL',v.peek(0x4d)[0],st(),flush=True)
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
def lab(f): return {m.group(1):int(m.group(2),16) for m in (re.match(r'\s*(\S+)\s*=\s*\$([0-9a-fA-F]+)',l) for l in open('/tmp/amigo/'+f)) if m}
def die(C,n):                    # hurt with one heart left
    v.poke(L['lives'],[3]); time.sleep(.2); e=time.time()+25
    while time.time()<e and v.peek(L['lives'])[0]==3: (v.pokes((0x17,[1]),(0x16,[0]),(C['tmin'],[59]),(C['tfr'],[3])),time.sleep(3)) if n==17 else v.pokes((0x17,[1]),(0x16,[0]),(C['ouch'],[1])); time.sleep(.013)
    ok(v.peek(L['lives'])[0]==2,n,'a life lost'); time.sleep(4.5)
def roof(C): place(188,8); v.poke(0x0e,[0,0]); v.poke(0x10,[0])
def drum(C): place(36,163); time.sleep(.3); v.poke(C['wst'],[0,110]); v.joy(1); time.sleep(.5); v.joy(0)
def paint(C): v.poke(C['noise'],[0]); place(80,163); time.sleep(.6); v.poke(C['wt'],[200]); place(80,40); v.poke(0x0e,[0,0xfe]); v.poke(0x10,[0])
def moon(C):
    e=time.time()+20
    while time.time()<e and v.peek(C['tvc'])[0]!=2: v.poke(C['tvt'],[1]); time.sleep(.1)
    v.poke(C['tvt'],[250]); place(255,80); v.poke(0x10,[0])
S=((14,6,7,0,'labels.txt',roof),(15,8,10,1,'cellar.txt',drum),(17,11,12,2,'bed.txt',paint),(18,13,14,3,'liv.txt',moon))
for n,own,bonus,i,f,go_in in S[2:]:
    C=lab(f); v.poke(L['bfound'],[0]*4); level(n); ok(kind()==own,n,'starts',kind(),'used',v.peek(C['used'])[0]); safe()
    go_in(C); ok(until(lambda:kind()==bonus,3),n,'in the bonus room'); ok(until(lambda:kind()==own,26),n,'out again'); time.sleep(1); shot('%d_out'%n)
    ok(v.peek(L['bfound']+i)[0]==bonus,n,'counted',list(v.peek(L['bfound'],4)))
    safe(); go_in(C); ok(not until(lambda:kind()==bonus,2),n,'not a second time in the same life')
    die(C,n); s=st(); ok(kind()==own and v.peek(C['used'])[0]==1,n,'the level again, the room is shut',s); shot('%d_again'%n)
    safe(); go_in(C); ok(not until(lambda:kind()==bonus,2),n,'not after a lost life either'); time.sleep(.5); shot('%d_shut'%n); print(n,st())
    v.poke(L['bfound'],[0]*4); level(n); safe(); go_in(C); ok(until(lambda:kind()==bonus,3),n,'a new game: open again'); until(lambda:kind()==own,26)
