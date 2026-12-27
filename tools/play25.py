# run by vicemon.py on the emulator machine: the ending - a name typed on the keyboard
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
    v.poke(0x4800+14,[27+int(c) for c in score]); v.poke(0x4d,[18]); v.poke(0x1c,[1]); time.sleep(.4); push(16)
    t=time.time(); c0=v.peek(0xd011)[0]
    while (v.peek(0xd011)[0]&0x20==0 or v.peek(0x5c00+22*40)[0]!=0x10) and time.time()-t<40: time.sleep(.1)
    print('ending up after',round(time.time()-t,1),'s'); time.sleep(2)

def key(c): v.poke(0x0277,[c]); v.poke(0xc6,[1]); time.sleep(.15)
end('030000'); print('higher: state',v.peek(0x34)[0])
for c in 'BOB\x14\x14\x14\x14KIM 2': key(ord(c))
print('typed',repr(name())); v.screenshot('/tmp/amigo/k1.png'); key(13); time.sleep(.3); print('after return: state',v.peek(0x34)[0],repr(name()),'best',[c-27 for c in B()[2:8]])
