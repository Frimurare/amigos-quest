# run by vicemon.py on the emulator machine: the cat in the kitchen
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


def nextlev(n,x0,left):
    v.poke(0x1c,[1]); time.sleep(.4); v.joy(16); time.sleep(.15); v.joy(0); time.sleep(.5)
    s=wait(lambda s:v.peek(0x4d)[0]==n and s['x']==x0 and s['won']==0 and s['left']==left,40); time.sleep(2.2); print('LEVEL',n,s,flush=True)
def J(name,x,y):                 # jump to x, tell if we ended at height y
    v.poke(0x16,[250]); s=jump(x); time.sleep(.3); s=st(); print(('ok  ' if s['y']==y else 'MISS'),name,s['x'],s['y'],'want',y,'left',s['left'],flush=True); return s['y']==y
def down():
    for _ in range(9):
        if st()['y']>=163: return
        v.joy(2); time.sleep(1.2); v.joy(0); time.sleep(.3)
def hunt(n,climb):
    for _ in range(14):
        v.poke(0x16,[250]); s=st()
        if s['mg'][n] or s['won']: return
        my=v.peek(0x24+n)[0]
        if s['y']!=my:
            down()
            if my<163: climb()
            continue
        m=v.peek(0x20,4); f=m[n]+256*m[2+n]
        if abs(f-s['x'])>50: go(f+(40 if s['x']>f else -40)); continue
        v.joy(8 if f>s['x'] else 4); time.sleep(.05); v.joy(16); time.sleep(.2); v.joy(0)
        if st()['mst'][n]: m=v.peek(0x20,4); go(m[n]+256*m[2+n])
    print('mouse',n,'NOT caught',st())

def pic(n): v.poke(0x16,[0]); time.sleep(.1); shot(n)
SP=L['spin']; SW=L['swim']; OP=L['open']; HP=L['hp']
def push(b=0): v.joy(16|b); time.sleep(.06); v.joy(b); time.sleep(.06)
def to(x,y,t=14):                     # swim there
    e=time.time()+t
    while time.time()<e:
        v.poke(0x16,[250]); s=st()
        if s['won']: return True
        b=8 if s['x']<x-3 else 4 if s['x']>x+3 else 0
        if abs(s['x']-x)<5 and abs(s['y']-y)<6: v.joy(0); return True
        if s['y']>y+2 and v.peek(SP)[0]<14: push(b)
        else: v.joy(b); time.sleep(.02)
    v.joy(0); print('  did not get to',x,y,st()); return False
def item(n,x,y): l=st()['left']; to(x,y); time.sleep(.15); print(('ok  ' if st()['left']<l else 'MISS'),n,st()['left'],flush=True)

def kill(n,tries=25,snap=None,lane=None):
    for q in range(tries):
        s=st()
        if s['mg'][n] or s['won']: break
        m=v.peek(0x20,6); fx=m[n]+256*m[2+n]; fy=m[4+n]; d=v.peek(0x26+n)[0]
        side=14 if s['x']>=fx else -14
        if lane and abs(s['y']-lane)>10: to(s['x'],lane,3)
        if abs(s['x']-fx)>60 or abs(s['y']-fy)>14: to(fx+side,min(fy+4,163),5); continue
        # tail towards it: turn away, then let go
        v.joy(8 if s['x']>=fx else 4); time.sleep(.06); v.joy(0)
        v.poke(0x48,[0]); h=v.peek(HP,2); v.joy(18); time.sleep(.12); v.joy(0)
        if snap and q%4==0: pic(snap)
        v.poke(0x16,[250]); time.sleep(1.1)
        if v.peek(HP,2)!=h: print('  hit, lives',list(v.peek(HP,2)),'speed',list(v.peek(L['mspd'],2)),flush=True)
    print('enemy',n,'gone' if st()['mg'][n] else 'STILL THERE','after',q,flush=True)
def bone(n,x,y): item(n,x,y)
def leave(n,x,y,nxt):
    print('bones shown',[c-27 for c in v.peek(0x4800+26,2)])
    print('left',st()['left'],'way out open',v.peek(OP)[0]); pic('p%d_open'%n); v.poke(0x16,[250]); v.joy(0)
    e=time.time()+12
    while time.time()<e and v.peek(0x4d)[0]==n: to(x,y,.6)
    v.joy(0); s=wait(lambda s:v.peek(0x4d)[0]==nxt and s['left']>3 and s['h']>0,40); time.sleep(2.4); print('LEVEL',v.peek(0x4d)[0],st(),flush=True)


G=lambda n,k=2: list(v.peek(L[n],k))
def gst(): return dict(on=G('gon'),x=[a+256*b for a,b in zip(G('gx'),G('gxh'))],y=G('gy'),stun=G('gstun'),paid=G('gpaid'),door=v.peek(L['door'])[0],drow=v.peek(L['drow'])[0])
sc=lambda: ''.join(str(c-27) for c in v.peek(0x4800+14,6))
def place(x,y): v.poke(0x0a,[x&255,x>>8]); v.poke(0x0d,[y])
def fartat(i,tries=6):                # stand beside guest i with the tail to it
    for _ in range(tries):
        g=gst(); s=st(); a=sc(); place(max(0,min(296,(g['x'][i]&511)+14)),g['y'][i]); v.poke(0x11,[0]); v.poke(0x48,[0]); v.poke(0x49,[0]); v.poke(0x16,[60]); v.joy(18); time.sleep(.1); v.joy(0); time.sleep(.15)
        if gst()['stun'][i]: print('  dizzy',i,gst(),a,'->',sc()); return True
    print('  NOT dizzy',gst(),st()); return False

def cw(n): v.poke(L['catw'],[n&255,n>>8])
low=lambda: v.poke(0x17,[3])

v.poke(0x16,[250]); t=time.time(); cw(20); wait(lambda s:gst()['on'][1]==1,5); X=[]
for _ in range(400):
    v.poke(0x16,[250]); g=gst(); X.append(g['x'][1])
    if not g['on'][1]: break
    if len(X)==12: shot('k1')
    time.sleep(.02)
c=v.peek(L['catw'],2); print('ran past',X[0],'->',X[-1],'next in',c[0]+256*c[1],'pictures',flush=True)
# back again, stand still: a paw
low(); place(150,163); v.poke(0x16,[0]); cw(2); a=time.time(); wait(lambda s:s['h']<3,8); print('hit: hearts',st()['h'],'cat at',gst()['x'][1],'Amigo',st()['x'],'sound',v.peek(0x1a)[0]); shot('k2'); time.sleep(.2); shot('k3')
wait(lambda s:gst()['on'][1]==0,8); print('gone',gst()['on'],gst()['x'])
# jump over it, from both sides, in time
for k in range(9):
    time.sleep(.3); low(); place(150,163); v.poke(0x16,[0]); cw(2); wait(lambda s:gst()['on'][1]==1,5); ok=0; e=time.time()+8
    while time.time()<e:
        g=gst(); s=st()
        if s['h']<3: who='cat' if v.peek(0x1a)[0]==11 else 'mouse or wasp at %s'%[s['mx'],g['x'][0],v.peek(L['gy'])[0]]; print('  bitten by',who,'Amigo',s['x'],s['y'],'cat',g['x'][1]); break
        if not g['on'][1]: ok=1; break
        d=abs((g['x'][1]-s['x']+32768)%65536-32768)
        if d<46+k*3 and s['y']==163: v.joy(1); time.sleep(.08); v.joy(0)
        time.sleep(.01)
    print('jumped over' if ok else 'HIT',k,'at distance',46+k*3,st()['h'],flush=True); wait(lambda s:gst()['on'][1]==0,8)
