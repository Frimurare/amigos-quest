# run by vicemon.py on the emulator machine: the laundry room, one thing at a time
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
def safe(n=250): v.poke(0x16,[n]); v.poke(0x17,[3]); v.poke(L['lives'],[3])
KEEP=True
def until(f,t=10):               # KEEP: always three hearts
    e=time.time()+t*1.6; k=0
    while time.time()<e:
        if f(): return True
        k+=1
        if KEEP: v.poke(0x17,[3]); v.poke(L['lives'],[3])
        time.sleep(.01)
    return False
def J(name,x,y):                 # jump to x, tell if we ended at height y
    safe(); jump(x); time.sleep(.3); s=st(); return ok(s['y']==y,'jump to '+name,s['x'],s['y'],'want',y,'left',s['left'])
def calm():                      # put the animals of the laundry room away
    v.poke(C['os'],[1,1]); v.poke(C['ot']+1,[255]); P('acool',255); v.poke(C['mt'],[255])
level(15)
# --- the spider on the thread
v.poke(0x17,[3]); place(200,163); P('acool',1); ok(until(lambda:O1('os')==3,12),'spider comes down'); until(lambda:O1('os')==4,3); print('hangs at',O1('oy'),'x',O('ox')); shot('w1')
v.poke(0x48,[0]); v.joy(16); time.sleep(.1); v.joy(0); ok(until(lambda:O1('os')==6,1),'a bark sends it up'); ok(until(lambda:O1('os')==1,5),'up again',O1('oy')); shot('w2')
print('thread cells left',sum(c==v.peek(L['lv_ring'])[0]+48 for c in v.peek(0x4800,1000)))
v.poke(0x17,[3]); v.poke(0x16,[0]); P('acool',1); until(lambda:O1('os')==4,12); a=sc(); x=O1('ox'); v.poke(0x44,[50,x,0,O1('oy')]); ok(until(lambda:O1('os')==5,1),'a fart curls it up',a,'->',sc()); safe(); time.sleep(1.5); shot('w3'); ok(until(lambda:O1('os')==1,8),'and climbs home',O1('oy'))
print('thread cells left',sum(c==v.peek(L['lv_ring'])[0]+48 for c in v.peek(0x4800,1000)))
KEEP=False; v.poke(0x17,[3]); v.poke(0x16,[0]); place(st()['x'],163); P('acool',1); ok(until(lambda:st()['h']<3,14),'hurts',st()['h']); KEEP=True; v.poke(0x17,[3]); safe()
# --- the one on the floor
safe(); place(60,163); a=sc(); v.poke(C['os']+1,[1]); v.poke(C['ot']+1,[1]); ok(until(lambda:O1('os',1)==2,2),'dashes'); g=O1('ox',1); v.poke(0x44,[50,g,O1('oxh',1),163]); ok(until(lambda:O1('os',1)==5,1),'a fart curls it up',a,'->',sc()); shot('w4')
# --- mice
safe(); place(280,163); v.poke(C['mt'],[1]); ok(until(lambda:O1('os',2)==1,4),'a mouse comes out'); time.sleep(.3); shot('w5'); v.poke(C['mt'],[1]); ok(until(lambda:O1('os',3)==1,4),'another one'); v.poke(C['mt'],[1]); safe(); time.sleep(1); print('mice',O('os',2,2),O('ox',2,2))
a=sc(); place(max(20,O1('ox',2)-40),163); v.poke(0x48,[0]); v.joy(16); time.sleep(.1); v.joy(0); time.sleep(.1); print('stunned',O('os',2,2)); s=O1('ox',2)+256*O1('oxh',2); place(s,163); ok(until(lambda:O1('os',2)==0,1),'caught',a,'->',sc())
# --- the machine spins
safe(); place(40,43); time.sleep(.3); s0=st(); v.poke(C['wst'],[1,2]); until(lambda:O1('wst')==2,3); time.sleep(.25); shot('w6'); time.sleep(1.2); ok(st()['x']>70 and st()['y']>43,'shaken off',s0['x'],s0['y'],'->',st()['x'],st()['y']); place(60,163); time.sleep(.6); shot('w7')
v.poke(0x17,[3]); safe(); until(lambda:O1('wst')==0,8); safe()
# --- the basket
print('basket',O('ox',4),O('oy',4),'left',st()['left']); calm(); place(26,43); time.sleep(.3); safe(); v.poke(C['wt'],[110]); v.joy(8); ok(until(lambda:O1('os',4)==1,4),'pushed off the tower',O('ox',4)); v.joy(0); ok(until(lambda:O1('os',4)==2,3),'on the floor',O('ox',4),O('oy',4)); shot('w8')
calm(); safe(); place(50,163); time.sleep(.3); l=st()['left']; a=sc(); v.joy(8); ok(until(lambda:O1('os',4)==3,6),'in front of the hole',O('ox',4),a,'->',sc(),'left',l,'->',st()['left']); v.joy(0); shot('w9')
v.poke(C['mt'],[1]); time.sleep(1.5); m=O('os',2,2); print('mice now',m)
