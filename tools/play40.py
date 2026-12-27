# run by vicemon.py on the emulator machine: the office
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
C={m.group(1):int(m.group(2),16) for m in (re.match(r'\s*(\S+)\s*=\s*\$([0-9a-fA-F]+)',l) for l in open('/tmp/amigo/off.txt')) if m}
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
def calm():                      # nobody on the desk, no plane, no coffee, no spark
    P('mt',255); v.poke(C['os'],[0,0,0]); P('pt',255); P('ct',255); P('spc',0); P('spt',255)
LV=19
level(LV); shot('a0'); s=st(); ok(s['left']==8 and kind()==15,'starts',s)
KEEP=True; r=[]; sp=set(); e=time.time()+22
while time.time()<e: r.append(O('os',0,4)+O('ox',0,2)+O('oxh',0,2)+O('oy',0,3)); sp.add(O1('spc')); v.poke(0x16,[250]); time.sleep(.1)
print(r[::10]); print('spark',sorted(sp)); ok(any(q[1]==2 for q in r) and any(q[2]==2 for q in r) and any(q[0]==1 for q in r) and min(sp-{0})<=28,'plane, coffee, mouse, spark have been'); shot('a1')
# the chair: jump on, ride, fart
calm(); place(130,163); time.sleep(.3); x=O1('ox',3); print('chair at',x); place(x-14,163); time.sleep(.1); v.joy(9); time.sleep(.16); v.joy(8); time.sleep(.25); v.joy(0); ok(until(lambda:O1('riding')==4,2),'on the chair',st()); time.sleep(1); a=O1('ox',3); print('rolled to',a,st()); shot('b1')
v.poke(0x11,[0]); v.poke(0x48,[0]); v.joy(18); time.sleep(.12); v.joy(0); time.sleep(.3); shot('b2'); time.sleep(3); s=st(); ok(O1('riding')==4 and O1('ox',3)+256*O1('oxh',3)>a+60,'the fart drives it',a,'->',O1('ox',3)+256*O1('oxh',3),s)
v.poke(0x11,[2]); v.poke(0x48,[0]); v.joy(18); time.sleep(.12); v.joy(0); time.sleep(3); print('back',O1('ox',3)+256*O1('oxh',3),st())
v.poke(0x11,[2]); v.poke(0x48,[0]); v.joy(18); time.sleep(.12); v.joy(0); time.sleep(3); print('back',O1('ox',3)+256*O1('oxh',3),st())
v.poke(0x11,[2]); v.poke(0x48,[0]); v.joy(18); time.sleep(.12); v.joy(0); time.sleep(3); print('wall',O1('ox',3)+256*O1('oxh',3),st())
v.joy(1); time.sleep(.3); v.joy(0); time.sleep(1); print('jumped off to',st()); v.poke(C['ox']+3,[140]); P('chh',0); P('chl',0); place(152,130); v.poke(0x10,[0]); time.sleep(.4); J('desk from the chair',160,107)
# the keyboard
calm(); place(90,107); time.sleep(.1); J('the keyboard',100,99); 
for k in range(6):
    v.joy(8); until(lambda:st()['x']>=146,3); v.joy(4); until(lambda:st()['x']<=88,3)
    if k==1: shot('c1')
v.joy(0); print('typed',O1('typed'),'sent',O1('sent')); ok(O1('sent')==1,'the mail is sent',st(),sc()); time.sleep(.8); shot('c2')
# the way up
calm(); place(160,107); time.sleep(.2); J('the tank',178,75); J('the monitor',150,35); go(108); print(st()); place(178,75); time.sleep(.2); go(216); print('printer',st()); J('lamp',240,43); go(264); time.sleep(.2); print(st()); place(280,107); time.sleep(.2); J('coffee maker',290,75); shot('d1')
# the plane
calm(); place(214,83); time.sleep(.2); P('pt',12); ok(until(lambda:O1('os',1)==2,3),'it flies'); shot('e0'); v.joy(4); until(lambda:O1('riding')==2 or st()['x']<150,3); v.joy(0); s=st(); print('ride?',O1('riding'),s,O1('ox',1),O1('oy',1))
calm(); place(206,83); time.sleep(.2); P('pt',12); until(lambda:O1('os',1)==1,3); v.joy(1); time.sleep(.25); v.joy(0); ok(until(lambda:O1('riding')==2,2),'on the plane',st()); time.sleep(1); shot('e1'); until(lambda:st()['x']<90,4); s=st(); v.joy(1|4); time.sleep(.5); v.joy(0); time.sleep(.6); s2=st(); ok(s2['y']==19,'from the plane to the rail',s,s2); go(30); time.sleep(.2); shot('e2')
# mice: bite, stomp, dizzy
KEEP=False; v.poke(0x1e,[5])       # the lid stays shut
def cm(x,*more): v.pokes((C['os'],[1]),(C['ox'],[x&255]),(C['oxh'],[x>>8]),(C['oy'],[107]),(C['od'],[0]),(C['ot'],[0]),*more)
calm(); v.poke(0x17,[3]); place(200,107); time.sleep(.1); v.poke(0x16,[0]); cm(190); ok(until(lambda:st()['h']==2,2),'bitten',st())
calm(); v.poke(0x17,[3]); n=st()['left']; cm(150,(0x0a,[158,0]),(0x0d,[80]),(0x10,[0]),(0x16,[0])); ok(until(lambda:O1('os')==2,2),'clicked',st()); shot('f1'); time.sleep(.6); ok(st()['left']==n-1 and st()['h']==3,'one less',st())
KEEP=True; calm(); place(200,107); time.sleep(.1); cm(230,(0x44,[50]),(0x45,[235,0]),(0x47,[107])); time.sleep(.1); ok(O1('ot')>36,'dizzy',O1('ot')); shot('f2'); v.joy(8); ok(until(lambda:O1('os')==2,2),'caught from the side'); v.joy(0)
# coffee and spark hurt, the bed heals
KEEP=False; calm(); v.poke(0x17,[3]); place(150,107); time.sleep(.1); v.pokes((0x16,[0]),(C['os']+2,[2]),(C['ot']+2,[80]),(C['ox']+2,[150]),(C['oxh']+2,[0]),(C['oy']+2,[107])); ok(until(lambda:st()['h']==2,2),'hot coffee',st()); shot('g1')
calm(); place(260,163); time.sleep(.2); v.poke(0x16,[0]); P('spt',40); ok(until(lambda:st()['h']==1,3),'the spark',st()); shot('g2'); calm()
place(28,163); v.poke(0x14,[0,0]); ok(until(lambda:st()['h']==2,6),'a nap heals',st()); shot('g3')
# the last things: the lid opens, he jumps in
v.poke(L['taken']+1,[0]); T=v.peek(L['taken'],5); print('taken',list(T)); KEEP=True; place(14,19); 
for i,(x,y) in enumerate(((28,19),(116,35),(270,43),(284,150),(140,140))):
    if not v.peek(L['open'])[0] and not v.peek(L['taken']+i)[0]: v.poke(0x1e,[1]); place(x,y); v.poke(0x10,[0]); time.sleep(.5); break
s=st(); ok(v.peek(L['open'])[0]==1,'the lid is open',s); time.sleep(1.5); shot('h1'); time.sleep(.6); shot('h2'); place(160,107); time.sleep(.2); v.joy(9); time.sleep(.5); v.joy(0)
ok(until(lambda:v.peek(0x4d)[0]==LV+1,8),'into the tank',st())
print('end',st(),sc())
