# run by vicemon.py on the emulator machine: the ending - picture, new high score, name by joystick, start again
import re,functools
print=functools.partial(print,flush=True)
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



B=lambda: list(v.peek(0x0340,16))
def name(): return ''.join(" ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789=x!.'-"[c] for c in B()[8:])
def push(j,t=.12): v.joy(j); time.sleep(t); v.joy(0); time.sleep(.12)
def end(score):
    v.poke(0x4800+14,[27+int(c) for c in score]); v.poke(0x4d,[23]); v.poke(0x1c,[1]); time.sleep(.4); push(16)
    t=time.time(); c0=v.peek(0xd011)[0]
    while (v.peek(0xd011)[0]&0x20==0 or v.peek(0x5c00+22*40)[0]!=0x10) and time.time()-t<40: time.sleep(.1)
    print('ending up after',round(time.time()-t,1),'s'); time.sleep(2)
# really go to the last level first, so that its file is the one in memory
v.poke(0x4d,[22]); v.poke(0x1c,[1]); time.sleep(.4); push(16)
wait(lambda s:v.peek(0x4d)[0]==23 and s["x"]==10 and s['won']==0,40); time.sleep(2.5); print('last level, kind',v.peek(0x3769)[0]); shot('e00')
end('024650'); v.screenshot('/tmp/amigo/e0.png'); print('best',B(),'state',v.peek(0x34)[0])
f=set()
for _ in range(20): f.add(v.peek(0x30)[0]); time.sleep(.08)
print('fire pictures seen',sorted(f))
for n in (21,12,6):                       # U L F, counted up from blank
    while v.peek(0x0348+v.peek(0x35)[0])[0]!=n: push(1,.05)
    push(8)
print('name so far',repr(name())); v.screenshot('/tmp/amigo/e1.png')
push(16); time.sleep(.8); print('state',v.peek(0x34)[0],'name',repr(name())); v.screenshot('/tmp/amigo/e2.png')
push(16); time.sleep(1); wait(lambda s:v.peek(0xd011)[0]&0x7f==0x1b and v.peek(0x4d)[0]==1 and s['h']==3 and s['left']==5 and s['won']==0,60); time.sleep(2.5); s=(st(),'score',[c-27 for c in v.peek(0x4800+14,6)],'lives',v.peek(L['lives'])[0]); print('again',s); v.screenshot('/tmp/amigo/e3.png')
print('ok   level 1 is the kitchen again' if (v.peek(0x3769)[0],v.peek(0x3706,2)[0])==(0,50) else 'WRONG LEVEL after start again: kind %d start x %d'%(v.peek(0x3769)[0],v.peek(0x3706)[0]))
