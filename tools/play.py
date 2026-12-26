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
time.sleep(6)
wait(lambda s:s['h']==3 and s['left']==5,60); time.sleep(2.5); shot('1_start')
def jump(x=None):               # straight up, then steer to x in the air
    v.joy(1); s0=st(); wait(lambda s:s['g']==0,3)
    if x is not None:
        b=8 if s0['x']<x else 4
        v.joy(1|b); wait(lambda s:(s['x']>=x) if b==8 else (s['x']<=x),4)
    v.joy(1); s=wait(lambda s:s['g']!=0,4); v.joy(0); return s
def bark(): v.joy(16); time.sleep(.12); shot('bark'); v.joy(0)
s=jump(); print('straight jump lands',s)
v.joy(16); time.sleep(.12); shot('0_bark'); v.joy(0); time.sleep(.5)
go(70); shot('2_run')
print('to the counter',jump(110)); shot('3_counter')
print('to the sill',jump(66)); shot('4_sill')
print('back',jump(110))
go(225); shot('5_meatball')
print('to the shelf',jump(208)); shot('6_shelf')
print(st())
s=wait(lambda s:abs(s['mx']-s['x'])<60,10); bark(); s=st(); print('stunned',s)
go(s['mx']+4 if s['mx']<s['x'] else s['mx']-4); shot('7_caught')
go(215); print('gap',jump(262)); go(280); shot('8_bone2')
v.joy(2); time.sleep(1.3); v.joy(0); time.sleep(1); print('dropped',st()); shot('9_drop')
shot('11_oven')
v.poke(0x16,[250])                      # no bites while testing the end
for _ in range(12):
    s=st(); m=v.peek(0x20,6); f=m[1]+256*m[3]
    if s['won']: break
    if abs(f-s['x'])>50: go(f+(40 if s['x']>f else -40)); continue
    v.joy(8 if f>s['x'] else 4); time.sleep(.05); v.joy(16); time.sleep(.15); v.joy(0)
    s=st()
    if s['mst'][1]: m=v.peek(0x20,6); go(m[1]+256*m[3])
time.sleep(.6); print('end',st()); shot('12_won')
v.joy(16); time.sleep(.2); v.joy(0); time.sleep(2.5); shot('13_again')
time.sleep(12); shot('10_sleep')
