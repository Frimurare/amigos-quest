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
level(18); calm(); a=bytes(v.peek(0x6400,0x900))
# the ember
KEEP=False; v.poke(C['os']+2,[2]); v.poke(C['ot']+2,[120]); v.poke(C['ox']+2,[120]); v.poke(C['oxh']+2,[0]); v.poke(C['oy']+2,[163]); v.poke(0x17,[3]); v.poke(0x16,[0]); place(120,163); ok(until(lambda:st()['h']==2,2),'the ember burns',st()); shot('a1')
# a life lost: everything new, but the lives count
v.poke(L['lives'],[3]); P('used',1); P('tocome',2); P('fo',1,1,1,1); v.poke(C['os']+2,[2]); v.poke(C['ot']+2,[250]); v.poke(C['ox']+2,[120]); v.poke(C['oy']+2,[163]); v.poke(0x17,[1]); v.poke(0x16,[0]); place(120,163)
ok(until(lambda:v.peek(L['lives'])[0]==2,3),'a life lost'); time.sleep(2.5); s=st(); ok(s['h']==3 and s['left']==11 and s['x']==200 and O1('used')==0 and O1('tocome')>=5,'the room is new',s,'to come',O1('tocome'),'used',O1('used')); shot('a2')
# the time on the moon runs out without a single diamond
KEEP=True; calm(); n=st()['left']; b=sc(); chan(2); place(250,95); v.poke(0x10,[0]); ok(until(lambda:kind()==14,4) or (chan(2) and until(lambda:kind()==14,4)),'on the moon'); t=time.time(); ok(until(lambda:kind()==13,25),'time is up',round(time.time()-t,1)); time.sleep(1); s=st(); ok(s['left']==n and s['h']==3,'back in the room',s,sc()); shot('a3'); print('colours',v.peek(0xd027)[0]&15,v.peek(0xd01c)[0])
# taken things stay taken after the moon
print('taken',list(v.peek(L['taken'],5)))
# game over and a new game
KEEP=False; calm(); v.poke(L['lives'],[1]); v.poke(0x17,[1]); v.poke(C['os']+2,[2]); v.poke(C['ot']+2,[250]); v.poke(C['ox']+2,[120]); v.poke(C['oxh']+2,[0]); v.poke(C['oy']+2,[163]); v.poke(0x16,[0]); place(120,163); ok(until(lambda:v.peek(L['lives'])[0]==0,3),'game over'); time.sleep(2.5); shot('g1'); v.joy(16); time.sleep(.3); v.joy(0)
ok(until(lambda:v.peek(0x4d)[0]==1 and st()['h']==3 and st()['left']==5,40),'a new game',st()); time.sleep(3); shot('g2'); print('lives',v.peek(L['lives'])[0],'overlay',v.peek(L['ovlon'])[0])
# all done: on to the conservatory
level(18); calm(); v.poke(0x1e,[0]); v.poke(0x1c,[1]); time.sleep(1); shot('w1'); v.joy(16); time.sleep(.2); v.joy(0); s=wait(lambda s:v.peek(0x4d)[0]==19 and s['won']==0 and s['x']==10,40); time.sleep(2); ok(v.peek(0x4d)[0]==19 and v.peek(L['ovlon'])[0]==0,'on to the conservatory',st(),'colour',v.peek(0xd027)[0]&15); shot('w2')
print('end',st(),sc())
