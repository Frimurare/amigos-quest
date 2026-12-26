# run by vicemon.py on the emulator machine: plays level 1 and takes pictures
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
time.sleep(12)
wait(lambda s:s['h']==3 and s['left']==5,60); time.sleep(2.5); shot('1_start')
def jump(x=None):               # straight up, then steer to x in the air
    v.joy(1); s0=st(); wait(lambda s:s['g']==0,3)
    if x is not None:
        b=8 if s0['x']<x else 4
        v.joy(1|b); wait(lambda s:(s['x']>=x) if b==8 else (s['x']<=x),4)
    v.joy(1); s=wait(lambda s:s['g']!=0,4); v.joy(0); return s
def bark(): v.joy(16); time.sleep(.12); shot('bark'); v.joy(0)

gas=lambda: dict(gas=v.peek(0x44)[0],x=v.peek(0x45)[0]+256*v.peek(0x46)[0],nogas=v.peek(0x48)[0],bark=v.peek(0x13)[0])
v.joy(18); time.sleep(.3); print('fire+down together',gas()); shot('f1_cloud'); time.sleep(.6); print('held, one second later',gas()); shot('f2_puff')
time.sleep(1.5); print('still held, no new one:',gas()); v.joy(0); time.sleep(.2)
v.joy(16); time.sleep(.04); v.joy(18); time.sleep(.2); print('fire then down',gas()); v.joy(0); time.sleep(2.5)
v.joy(16); time.sleep(.2); print('fire only',gas()); v.joy(0); time.sleep(.5)
go(70); print(jump(110)); v.joy(18); time.sleep(.3); print('on the counter, must not drop',st(),gas()); v.joy(0); time.sleep(2.5)
v.joy(2); time.sleep(.6); v.joy(0); print('down only drops',st())
v.poke(0x16,[250])
def fm(): m=v.peek(0x20,6); return m[1]+256*m[3]
go(84); v.poke(0x16,[0]); go(80)                # nose to the left, tail towards the mouse
e=time.time()+15
while fm()>112 and time.time()<e: time.sleep(.01)
v.joy(18); time.sleep(.1); v.joy(0); time.sleep(.25); print(fm(),st(),gas()); shot('f3_hit')
time.sleep(1.5); print(st()); shot('f4_after'); print('score',[c-27 for c in v.peek(0x4800+14,6)])
