# run by vicemon.py on the emulator machine: H at the title shows the high scores, SPACE again goes back, fire starts from either
import re,os,subprocess
L={m.group(1):int(m.group(2),16) for m in (re.match(r'\s*(\S+)\s*=\s*\$([0-9a-fA-F]+)',l) for l in open('/tmp/amigo/labels.txt')) if m}
def ok(c,name,*a): print('ok  ' if c else 'MISS',name,*a,flush=True); return c
g=lambda n: v.peek(L[n])[0]
def wait(f,t=60):
    e=time.time()+t
    while time.time()<e:
        if f(): return True
        time.sleep(.05)
    return False
def shot(n): v.screenshot(f'/tmp/amigo/{n}.png')
XDO=os.path.expanduser('~/xdo/xdotool')      # apt-get download xdotool libxdo3 libxtst6 libxinerama1
env=dict(os.environ,DISPLAY=':99')
def typ(c,done):                 # until the machine has seen it
    w=subprocess.run([XDO,'search','--pid',str(v.p.pid)],env=env,capture_output=True,text=True).stdout.split()
    for k in range(4):
        subprocess.run([XDO,'windowfocus',w[-1]],env=env); subprocess.run([XDO,'keydown',c],env=env); time.sleep(.12); subprocess.run([XDO,'keyup',c],env=env)
        if wait(done,2): return True
    return False
ok(wait(lambda:g('intitle')==2),'title'); time.sleep(1); shot('a1'); a=v.peek(0x5c00,1000); am=v.peek(0x6000,8000)
ok(typ('h',lambda:g('h_on')==1),'H: the list'); time.sleep(1); shot('a2'); ok(g('h_mode')==0xc8 and v.peek(0xd011)[0]&0x7f==0x3b,'on the screen')
ok(typ('h',lambda:g('h_on')==0),'H: back'); time.sleep(1); ok(v.peek(0x5c00,1000)==a and v.peek(0x6000,8000)==am and g('h_mode')==0xd8,'the title again')
ok(typ('space',lambda:g('h_on')==1),'space: help'); time.sleep(1); b=v.peek(0x5c00,1000)
ok(typ('h',lambda:v.peek(0x5c00,1000)!=b),'H from there: the list'); time.sleep(1); shot('a3')
ok(typ('space',lambda:g('h_on')==0),'space: back'); time.sleep(1); ok(v.peek(0x5c00,1000)==a,'the title again'); ok(typ('h',lambda:g('h_on')==1),'H again: the list'); time.sleep(1); shot('a4')
typ('h',lambda:g('h_on')==0)
for i,c in enumerate('candy'): typ(c,lambda:g('c_n')>i)
ok(g('cheat')==1,'CANDY'); typ('h',lambda:g('h_on')==1); time.sleep(.6); typ('h',lambda:g('h_on')==0); time.sleep(1); shot('a5'); ok(v.peek(0x5c00+23*40,80)!=a[23*40:23*40+80],'its text is still there')
typ('h',lambda:g('h_on')==1); time.sleep(.5); v.joy(16); time.sleep(.3); v.joy(0); ok(wait(lambda:v.peek(0x17)[0]==3 and v.peek(0x1e)[0]==5 and v.peek(0xd011)[0]&0x10,40),'fire starts from there'); time.sleep(2); shot('a6')
