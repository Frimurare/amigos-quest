# run by vicemon.py on the emulator machine: the bedroom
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
C={m.group(1):int(m.group(2),16) for m in (re.match(r'\s*(\S+)\s*=\s*\$([0-9a-fA-F]+)',l) for l in open('/tmp/amigo/bed.txt')) if m}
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
def reset():                     # quiet, nothing flies
    P('noise',0); v.poke(C['os'],[0,0,0]); v.poke(C['mcool'],[255,255]); v.poke(C['ot']+2,[255]); P('tfr',150); P('tmin',5)
noise=lambda: O1('noise')
level(17); reset()
# too loud: the light, the hand, back to the start with one heart less
place(130,60); time.sleep(.6); v.poke(0x16,[0]); P('noise',250); v.joy(16); time.sleep(.15); v.joy(0); until(lambda:O1('cst')==1,2) if False else None
e=time.time()+3; KEEP=False
while time.time()<e and O1('cst')==0: P('noise',255)
ok(O1('cst')>0,'awake'); time.sleep(.3); shot('a1'); until(lambda:O1('cst')==2,3); time.sleep(.25); shot('a2'); until(lambda:O1('cst')==3,3); time.sleep(.2); shot('a3'); until(lambda:O1('cst')==0,4); time.sleep(.1); s=st(); ok(s['h']==2 and s['x']==216 and s['y']==163,'carried out',s,'noise',noise()); shot('a4')
# the alarm clock
reset(); P('tmin',59); P('tfr',20); ok(until(lambda:O1('alarm')==1 or O1('cst')>0,3),'it rings'); time.sleep(.4); shot('a5'); until(lambda:O1('cst')==0,6); time.sleep(.2); s=st(); ok(s['h']==1 and O1('tmin')==40,'snooze',s,O1('tmin')); shot('a6')
# last heart
v.poke(L['lives'],[3]); v.poke(0x16,[0]); P('tmin',59); P('tfr',20); ok(until(lambda:v.peek(L['lives'])[0]==2,8),'a life lost'); time.sleep(3); s=st(); ok(s['h']==3 and s['left']==7 and s['x']==216 and O1('cst')==0,'the room is new',s,list(v.peek(0x3700,6))); shot('a7')
# moth in his face
KEEP=True; reset(); place(216,163); v.poke(0x16,[0]); v.poke(C['os'],[1]); v.poke(C['ot'],[200]); v.poke(C['ox'],[205]); v.poke(C['oxh'],[0]); v.poke(C['oy'],[150]); KEEP=False
x=st()['x']; ok(until(lambda:O1('push')>0,4),'moth in his face'); time.sleep(.4); s=st(); ok(s['x']!=x,'pushed',x,s['x'],'noise',noise(),'moth',O1('os')); shot('m1')
v.poke(C['os'],[1]); v.poke(C['ot'],[200]); v.poke(C['ox'],[(st()['x']-22)&255]); v.poke(C['oxh'],[st()['x']-22>>8]); v.poke(C['oy'],[163]); v.poke(0x48,[0]); v.poke(0x26,[0]); v.joy(18); time.sleep(.12); v.joy(0); ok(until(lambda:O1('os')==2,1.5),'moth dizzy'); time.sleep(.3); shot('m2')
# the dust bunny
reset(); place(150,163); v.poke(C['os']+2,[1]); v.poke(C['ox']+2,[110]); n=0; v.joy(4); ok(until(lambda:O1('push')>0,4),'atchoo'); v.joy(0); time.sleep(.1); shot('m3'); time.sleep(.4); print('noise',noise(),st()); 
# the fart makes them turn over
reset(); place(100,60); time.sleep(.8); P('wt',250); v.poke(0x48,[0]); v.joy(18); time.sleep(.12); v.joy(0); a=time.time(); ok(until(lambda:O1('wst')==1,3),'wave after the fart',round(time.time()-a,2)); 
# the river
reset(); P('used',0); place(80,163); time.sleep(.6); P('wt',200); place(80,40); v.poke(0x0e,[0,0xfe]); v.poke(0x10,[0]); ok(until(lambda:kind()==12,2),'in the painting'); time.sleep(.5); shot('r1')
P('csec',8); go(50); until(lambda:v.peek(C['bx'])[0]<70 and O1('bd')==0,6); v.joy(8); until(lambda:O1('rid')!=0 or kind()!=12,2); v.joy(0); r=[]
for k in range(8): r.append((st()['x'],st()['y'],O1('rid'),O1('bx'))); time.sleep(.1)
print('boat',r); shot('r2'); ok(all(q[2] for q in r) and r[-1][0]>r[0][0]+15,'rides'); jump(); v.joy(8); ok(until(lambda:kind()==11,9),'out again'); v.joy(0); time.sleep(.2); shot('r3'); time.sleep(1); s=st(); print(s,'left',s['left'],sc()); shot('r4'); print('doors',O('dst',0,8))
# into the water
P('used',0); place(80,163); time.sleep(.6); P('wt',200); place(80,40); v.poke(0x0e,[0,0xfe]); v.poke(0x10,[0]); ok(until(lambda:kind()==12,2),'in the painting again'); time.sleep(.5); P('csec',8); h=st()['h']; place(150,120); v.poke(0x10,[0]); a=time.time(); ok(until(lambda:kind()==11,2),'wet',round(time.time()-a,2)); time.sleep(.6); s=st(); ok(s['h']==h and s['y']<125,'dry on the bed',s)
# all taken: on to the conservatory
v.poke(0x1e,[0]); v.poke(0x1c,[1]); time.sleep(1); shot('w1'); v.joy(16); time.sleep(.2); v.joy(0); s=wait(lambda s:v.peek(0x4d)[0]==18 and s['won']==0 and s['x']==200,40); time.sleep(2); ok(v.peek(0x4d)[0]==18 and kind()==13,'on to the living room',st()); shot('w2')
print('end',st(),sc())
print('ok  ' if v.peek(L['bfound']+2)[0]==12 else 'MISS','the bonus level is counted',list(v.peek(L['bfound'],4)))
