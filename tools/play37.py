# run by vicemon.py on the emulator machine: the living room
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
C={m.group(1):int(m.group(2),16) for m in (re.match(r'\s*(\S+)\s*=\s*\$([0-9a-fA-F]+)',l) for l in open('/tmp/amigo/liv.txt')) if m}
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
def calm():                      # no rats, no ember
    P('rt',255); v.poke(C['os'],[0,0,0]); P('et',255)
def chan(n): P('tvc',(n-1)%3); P('tvt',1); time.sleep(.1); return O1('tvc')
level(18); shot('a0'); s=st(); ok(s['left']==11 and kind()==13,'starts',s,'to come',O1('tocome'))
KEEP=True
# rats come
ok(until(lambda:O1('os')==1 or O1('os',1)==1,5),'a rat'); time.sleep(.5); shot('a1'); r=[]
e=time.time()+14
while time.time()<e: r.append((O1('os'),O1('ox')+256*O1('oxh'),O1('oy'),O1('os',1),O1('ox',1)+256*O1('oxh',1),O1('oy',1),O1('os',2))); v.poke(0x16,[250]); time.sleep(.25)
print('rats',r[::3]); ok(max(q[1] for q in r)>250 and min(q[1] for q in r if q[0])<60,'they run the whole floor',min(q[1] for q in r),max(q[1] for q in r)); print('heights',sorted({q[2] for q in r}|{q[5] for q in r})); shot('a2')
ok(any(q[6]==1 for q in r) and any(q[6]==2 for q in r),'an ember flew and lay',O1('os',2))
# stomp
calm(); n=st()['left']; v.poke(C['os'],[1]); v.poke(C['ox'],[200]); v.poke(C['oxh'],[0]); v.poke(C['oy'],[163]); v.poke(C['og'],[1]); v.poke(C['ot'],[0]); v.poke(C['od'],[0]); v.poke(0x16,[0]); v.poke(0x17,[3]); v.poke(C['ox'],[200]); place(204,138); v.poke(0x10,[0]); KEEP=False
P('used',1)
ok(until(lambda:O1('os')==2,2),'stomped',st()); time.sleep(.1); shot('b1'); time.sleep(.8); s=st(); k=v.peek(L['taken']+4)[0]; ok(s['left']==n-1-(k!=0) and s['h']==3,'one less, and the sausage' if k else 'one less',s,sc())
# bite
calm(); v.poke(C['os'],[1]); v.poke(C['ox'],[170]); v.poke(C['oy'],[163]); v.poke(C['og'],[1]); v.poke(C['od'],[0]); v.poke(C['oxh'],[0]); place(180,163); v.poke(0x17,[3]); v.poke(0x16,[0]); ok(until(lambda:st()['h']==2,2),'bitten',st()); 
# bark turns it round, fart makes it dizzy, dizzy = caught
KEEP=True; calm(); v.poke(C['os'],[1]); v.poke(C['ox'],[130]); v.poke(C['oy'],[163]); v.poke(C['og'],[1]); v.poke(C['od'],[0]); v.poke(C['oxh'],[0]); v.poke(C['ot'],[0]); place(200,163); v.poke(0x16,[250]); v.joy(16); time.sleep(.2); v.joy(0); ok(until(lambda:O1('od')==2,1),'a bark turns it',O1('ox'))
calm(); place(200,163); v.poke(0x48,[0]); v.joy(4); time.sleep(.1); v.joy(0); v.poke(C['os'],[1]); v.poke(C['ox'],[230]); v.poke(C['oy'],[163]); v.poke(C['og'],[1]); v.poke(C['od'],[0]); v.joy(18); time.sleep(.15); v.joy(0); time.sleep(.05); print('gas',list(v.peek(0x44,4)),'rat',O1('ox'),O1('ot')); x=v.peek(0x45)[0]+10; v.poke(0x44,[50]); v.poke(C['oxh'],[0]); v.poke(C['oy'],[163]); v.poke(C['og'],[1]); v.poke(C['ox'],[x]); r=[(v.peek(0x44)[0],O1('ox'),O1('oy'),O1('ot')) for _ in range(12)]; ok(any(q[3] for q in r),'dizzy',r); shot('b2')
# the trampoline
P('ft',*([200]*4)); P('fo',0,0,0,0); P('ft',1,1,1,1); time.sleep(.1); P('fo',1,1,1,1); P('ft',1,1,1,1); time.sleep(.1); P('ft',*([250]*4)); print('shut',O('fo',0,4)); calm(); place(128,95); v.poke(0x10,[0]); v.joy(1); m=[]; t=255; e=time.time()+9
while time.time()<e:
    s=st(); t=min(t,s['y']); v.poke(0x16,[250])
    if s['y']>118 and t<115: m.append(t); t=255
P('used',0); v.joy(0); ok(len(m)>3 and m[-1]<m[0]-20,'higher every time',m); shot('c1')
# a rat on the sofa flies
time.sleep(.8); calm(); n=st()['left']; v.poke(C['os'],[1]); v.poke(C['oxh'],[0]); v.poke(C['ox'],[90]); v.poke(C['oy'],[123]); v.poke(C['og'],[1]); v.poke(C['ot'],[250]); place(126,95); v.poke(0x10,[0]); ok(until(lambda:O1('os')==2,2),'flies off the sofa'); time.sleep(.25); shot('c2')
# the way up
calm(); place(205,131); time.sleep(.3); print(st()); J('branch 1',200,83)
for i in range(4): P('fo',*([0]*4)); 
P('ft',*([1]*4)); time.sleep(.2); print('flowers',O('fo',0,4),O('ft',0,4)); shot('d1')
P('ft',*([200]*4)); place(130,123); time.sleep(.2); J('flower 1',127,75); J('branch 2',110,59); P('ft',*([200]*4)); J('flower 2',134,43); J('branch 3',172,35); go(200); shot('d2'); J('the television',242,43); go(258); print(st())
place(110,59); time.sleep(.2); P('ft',*([200]*4)); J('flower 4',90,27); shot('d3'); P('fo',1,1,1,1); P('ft',*([24]*4)); time.sleep(.35); shot('d4'); ok(until(lambda:st()['y']>40,3),'falls when it closes',st())
# channels
for k in (0,1,2): print('channel',chan(k)); shot('e%d'%k)
place(190,100); v.poke(0x10,[0]); k=O1('tvc'); P('tvt',200); time.sleep(.6); ok(O1('tvc')!=k,'remote control',k,O1('tvc'),st())
# the moon
chan(2); place(250,115); time.sleep(.3); print(st()); chan(2); v.joy(1); ok(until(lambda:kind()==14,3),'on the moon'); v.joy(0); time.sleep(.4); shot('m0'); t=time.time(); time.sleep(1); v.joy(9); m=[]; a=0
while kind()==14 and time.time()-t<30:
    s=st(); m.append((round(time.time()-t,1),s['x'],s['y'],s['g'],O1('csec')))
    if len(m) in (40,90,140): shot('m%d'%(len(m)//40))
    b=8 if s['x']<250 and a==0 else 4; a=1 if s['x']>=250 else 0 if s['x']<20 else a; b=4 if a else 8
    v.joy(b if s['g'] else b|1); time.sleep(.03)
v.joy(0); print('flight',m[::12]); print('time',round(time.time()-t,1),'diamonds',O1('nth'),sc()); time.sleep(1); shot('m9'); s=st(); ok(kind()==13,'home again',s,'used',O1('used')); time.sleep(1); print(st())
chan(2); place(255,80); v.poke(0x10,[0]); time.sleep(.3); ok(kind()==13,'only once')
print('end',st(),sc())
