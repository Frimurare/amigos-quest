# run by vicemon.py on the emulator machine: plays level 5, the hot tub and takes pictures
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
SP=L['spin']; SW=L['swim']
v.poke(0x4d,[5]); nextlev(6,14,7); v.poke(L['gon'],[0,0]); shot('h0')     # the red fish have their own tests (21, 22)
v.joy(16); time.sleep(.1); v.joy(0); time.sleep(.1); print('bark on the rim (want 0):',z(0x13),z(0x4b))
v.joy(8); wait(lambda s:v.peek(SW)[0]==1,5); v.joy(0); print('in the water',st())
y0=st()['y']; time.sleep(1.5); print('sinks',y0,'->',st()['y'])
def push(b=0): v.joy(16|b); time.sleep(.06); v.joy(b); time.sleep(.06)
y0=st()['y']; push(); time.sleep(.15); print('one push',y0,'->',st()['y'],'bark',z(0x13)); pic('h1')
time.sleep(3); y0=st()['y']; e=0
while st()['y']>70 and e<60: push(); e+=1
print('many pushes',y0,'->',st()['y'],'after',e)
v.joy(16); time.sleep(1.5); v.joy(0); print('held, one push only: y',st()['y'])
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
item('bone left',32,108); item('bone lamp',168,84); pic('h2'); item('bone right',256,84); item('bone bottom',136,160); pic('h3')
to(134,62)
for i in range(12):                   # leap for the meatball
    l=st()['left']; to(134,58,3); push(); push(); time.sleep(.5)
    if st()['left']<l: print('ok   meatball by leaping, try',i+1); break
else: print('MISS meatball')
for n in (0,1):
    for k in range(20):
        s=st()
        if s['mg'][n] or s['won']: break
        m=v.peek(0x20,6); fx=m[n]+256*m[2+n]; fy=m[4+n]; r=v.peek(0x26+n)[0]==0
        to(fx+14 if fx<270 else fx-14,fy+6,4)
        v.poke(0x48,[0]); v.joy(4 if False else 0); v.joy(18); time.sleep(.1); v.joy(0)
        if k==1 or n==1: shot('h%d'%(4+n))
        time.sleep(.9)
    print('fish',n,'gone' if st()['mg'][n] else 'STILL THERE',st(),flush=True)
shot('h6'); s=st(); print('END 5',s)
v.joy(0); time.sleep(.4); v.joy(16); time.sleep(.15); v.joy(0); time.sleep(.5); print('on to level 7',wait(lambda s:v.peek(0x4d)[0]==7 and s['left']==7,40))
