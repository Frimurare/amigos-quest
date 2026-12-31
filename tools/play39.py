# run by vicemon.py on the emulator machine: a life lost, game over and back to the title, the word CANDY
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
import subprocess,os
def ok(c,name,*a): print('ok  ' if c else 'MISS',name,*a,flush=True); return c
hud=lambda n=7: list(v.peek(0x4800,n)); LV=lambda: v.peek(L['lives'])[0]
SPR=v.peek(0x6400,0x900); XDO=os.path.expanduser('~/xdo/xdotool')      # apt-get download xdotool libxdo3 libxtst6 libxinerama1; dpkg -x
BIG=v.peek(0x7c00,0x200)
def die(barks=False):             # the last heart goes, by the wasp or a mouse; barks: he presses fire all the time
    n=LV(); v.poke(0x17,[1]); e=time.time()+15
    while time.time()<e and LV()==n and st()['h']<2: m=v.peek(0x20,6); v.poke(0x16,[0]); place(min(296,m[0]+256*m[2]),m[4]); time.sleep(.02)
    return time.time()
def intitle(t=60):
    e=time.time()+t
    while time.time()<e and v.peek(L['intitle'])[0]!=2:                  # through the churchyard
        time.sleep(.3)
        if v.peek(L['intitle'])[0]==0 and v.peek(0xdd00)[0]&3==2 and v.peek(0x5c00+22*40)[0]==0x10: v.joy(16); time.sleep(.15); v.joy(0)
    return v.peek(L['intitle'])[0]==2
def fire(): v.joy(16); time.sleep(.2); v.joy(0)
def kitchen(): return wait(lambda s:v.peek(0x4d)[0]==1 and s['h']==3 and s['left']==5 and s['won']==0 and v.peek(0xd011)[0]&0x7f==0x1b and v.peek(L['intitle'])[0]==0,60)
ok(LV()==5,'five lives',LV()); v.poke(L['lives'],[3]); die(); time.sleep(.5); shot('a1'); ok(LV()==2,'two lives left',LV()); time.sleep(2); s=st(); shot('a2'); ok(hud()[:5]==[1,13,9,7,15] and hud()[6]==29 and s['h']==3 and s['x']==50,'the kitchen again, x2',hud(),s); ok(v.peek(0x7c00,0x200)==BIG,'the sprites are whole')
die(); time.sleep(.5); shot('a3'); ok(LV()==1,'one life left'); time.sleep(2)
v.poke(0x480e,[27,27,28,29,30,27]); die(); t=time.time(); n=0       # hammers on the button from the start
while time.time()-t<2.0: v.joy(16); time.sleep(.06); v.joy(0); time.sleep(.06); n+=1
shot('a4'); ok(hud(4)==[7,1,13,5] and v.peek(0xd015)[0]==255,'GAME OVER stays, however he barks',n,'lives',LV(),'d015',v.peek(0xd015)[0])
time.sleep(1.6); shot('a5'); ok(hud(4)==[7,1,13,5],'waits for fire'); fire(); time.sleep(1.5); shot('a6'); t=time.time(); ok(intitle(),'the title again, after',round(time.time()-t+1.5,1)); time.sleep(.5); shot('a7'); fire(); s=kitchen(); time.sleep(2.5); shot('a8')
ok(LV()==5 and v.peek(0x480e,6)==bytes([27]*6) and v.peek(0x7c00,0x200)==BIG and v.peek(0x6400,0x900)==SPR,'a new game: five lives, no points',LV(),s)
# game over far away: basement, then the title and CANDY
level(15); v.poke(L['lives'],[1]); v.poke(0x17,[1]); v.poke(0x16,[0]); e=time.time()+40
while time.time()<e and hud(4)!=[7,1,13,5]: place(200,163); v.poke(0x17,[1]); time.sleep(.3)
time.sleep(4); shot('b1'); fire(); ok(intitle(),'title after the basement'); shot('b2')
env=dict(os.environ,DISPLAY=':99'); w=subprocess.run([XDO,'search','--pid',str(v.p.pid)],env=env,capture_output=True,text=True).stdout.split(); print('windows',w)
def typ(t):
    for x in w[-1:]: subprocess.run([XDO,'windowfocus',x],env=env)
    for c in t: subprocess.run([XDO,'keydown',c],env=env); time.sleep(.12); subprocess.run([XDO,'keyup',c],env=env); time.sleep(.08)
for c in 'candy':
    ok(v.peek(L['cheat'])[0]==0,'not yet',v.peek(L['c_n'])[0]); n=v.peek(L['c_n'])[0]
    for k in range(3):
        typ(c); time.sleep(.2)
        if v.peek(L['c_n'])[0]>n: break
    print(c,'pressed',k+1,'times')
time.sleep(.3); ok(v.peek(L['cheat'])[0]==1,'CANDY',v.peek(L['c_n'])[0]); shot('b3')
if v.peek(L['cheat'])[0]==0: v.poke(L['cheat'],[1])
fire(); s=kitchen(); time.sleep(2.5); shot('b4'); ok(hud()==[3,15,23,1,18,4,0],'COWARD',hud())
for k in range(4):
    v.poke(0x17,[1]); e=time.time()+10
    while time.time()<e and st()['h']==1: m=v.peek(0x20,6); v.poke(0x16,[0]); place(min(296,m[0]+256*m[2]),m[4]); time.sleep(.02)
    time.sleep(.4); shot('b5') if k==0 else None; time.sleep(1.8)
ok(LV()==5 and st()['h']==3 and hud()==[3,15,23,1,18,4,0],'four deaths, still alive',LV(),hud())
