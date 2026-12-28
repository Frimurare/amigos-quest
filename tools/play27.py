# run by vicemon.py on the emulator machine: the apple tree: every branch, apples, thin branches, crows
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
    for _ in range(6):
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


Y=lambda n,k=1: list(v.peek(L[n],k))
def enter(n,x,left,t=40):                # to level n through the ordinary way
    v.poke(0x4d,[n-1]); nextlev(n,x,left)
def deer(): d=v.peek(L['dex_'],7); return dict(x=d[0],dir=d[1],wait=d[3],bolt=d[4],ride=d[6])
def oget(i): return dict(x=(Y('ox',3)[i]+256*Y('oxh',3)[i]),y=Y('oy',3)[i],s=Y('os',3)[i],t=Y('ot',3)[i],d=Y('od',3)[i])
def pfart(i):                            # a cloud right where it is
    for _ in range(60):
        g=oget(i)
        if g['s'] in (1,2,3,4) and 20<g['x']<280: break
        if g['s']==0: v.poke(L['ot']+i,[1])
        time.sleep(.1)
    a=sc(); g=oget(i); v.poke(0x44,[50,g['x']&255,g['x']>>8,min(163,g['y'])]); time.sleep(.12); g=oget(i); print('  ',i,g,a,'->',sc()); return g['s']==5
enter(13,20,13); shot('t1')
def hop(name,x0,y0,x,y): v.poke(0x16,[250]); place(x0,y0); time.sleep(.3); J(name,x,y)
v.poke(L['ot'],[255,255])
hop('from the ground to the low branch',165,163,178,123); go(196); go(226)
hop('left bough',180,123,120,91); go(76); go(110)
hop('right bough from the left one',130,91,184,59); go(236)
hop('left tip',66,91,56,51); go(28)
hop('small one to the right',240,59,250,59) if False else None
hop('top left from the left tip',60,51,92,27); go(120); go(100)
hop('top right',184,59,196,19); go(220)
hop('right corner',240,123,262,91); go(284)
hop('thin right',240,59,282,59); hop('thin top left',50,51,28,19); hop('thin low left',60,91,20,115) if False else None
hop('thin low',60,163,94,123); hop('thin far left from the thin low one',94,123,24,115)
v.poke(0x16,[250]); place(236,123); time.sleep(.3); v.joy(1|8); time.sleep(.3); v.joy(8); wait(lambda s:s['x']>=278,2); v.joy(0); wait(lambda s:s['g']!=0,3); shot('t2'); v.poke(0x16,[250]); place(276,163); time.sleep(.3); v.joy(1); time.sleep(.5); v.joy(0); time.sleep(.6); print('left',st()['left'],'taken',Y('taken',6),Y('th',8),'won',st()['won']); v.poke(0x1e,[5]); v.poke(0x1c,[0])
# a thin branch breaks
v.poke(0x16,[250]); place(285,59); time.sleep(.3); a=st(); t=time.time(); wait(lambda s:s['g']==0,4); print('broke after',round(time.time()-t,2),'s',Y('bst',4)); shot('t3'); wait(lambda s:s['g']!=0,4); print('fell to',st()['y']); time.sleep(5.5); print('grown again',Y('bst',4)); shot('t4'); hop('and it carries',240,59,282,59)
# crows: with an open mind to where he stands
v.poke(0x16,[0]); place(130,91); v.poke(L['ot'],[1,1]); h=st()['h']; seen=set(); t=time.time()
while time.time()-t<14 and st()['h']==h:
    g=oget(0); seen|={g['s'],oget(1)['s']}
    if 3 in (g['s'],oget(1)['s']) and 'x' not in seen: shot('t5'); seen.add('x')
    time.sleep(.03)
print('crow bites after',round(time.time()-t,1),'s: hearts',h,'->',st()['h'],'states seen',seen)
v.poke(0x17,[3]); time.sleep(.2); v.poke(0x16,[90]); print('crow dizzy',pfart(0) or pfart(1)); shot('t6')
v.poke(0x16,[250]); g=oget(1); v.poke(L['os'],[1,1]); v.poke(L['ox'],[100,160]); v.poke(L['oxh'],[0,0]); v.poke(L['oy0'],[80,80]); place(130,91); time.sleep(.1); v.joy(16); time.sleep(.25); v.joy(0); print('bark: crows away',Y('os',2),Y('ocool',2))
# dying puts everything back
v.poke(L['lives'],[3]); v.poke(0x17,[1]); v.poke(0x16,[0]); place(130,91); v.poke(L['ot'],[1,1]); t=time.time()
while v.peek(L['lives'])[0]==3 and time.time()-t<25: v.poke(0x16,[0]) if st()['h']==1 else None; time.sleep(.05)
time.sleep(1.5); print('life lost: lives',v.peek(L['lives'])[0],st()); shot('t7')
v.poke(0x1e,[1]); v.poke(L['taken'],[1,1,1,1,0]); v.poke(L['th'],[1]*8); left=st()['left']; go(280); hop('last bone',250,163,284,163) if False else None
