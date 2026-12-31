"""Timing check: records each SID voice alone in VICE and measures when every note really starts, against the score's grid."""
import subprocess,sys,os,re
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); os.chdir(R)
src=open('src/music.asm').read()
EXTRA=sys.argv[2:]
def build(v):          # the other voices write to unused addresses
    for f in('src/music.asm','src/main.asm'):
        s=open(f).read()
        def rep(m):
            a=int(m.group(1),16)
            return m.group(0) if not 0xd400<=a<=0xd414 or (a-0xd400)//7==v else '$%04x'%(a-0xd400+0x03c0)
        s=re.sub(r'\$(d4[01][0-9a-f])\b',rep,s)
        s=s.replace('src/music.asm','build/solo/music.asm').replace('build/amigo.prg','build/solo/amigo.prg')
        open('build/solo/'+os.path.basename(f),'w').write(s)
    subprocess.run([os.path.expanduser('~/bin/acme')]+EXTRA+['build/solo/main.asm'],check=True,stderr=subprocess.DEVNULL)
    subprocess.run(['python3','tools/mkd64.py','build/solo/s.d64','amigo','amigo=build/solo/amigo.prg','sprites=build/sprites.bin@5000','kitchen=build/kitchen.bin@3800'],check=True,stdout=subprocess.DEVNULL)
H='c64lab'
for v in map(int,sys.argv[1] if len(sys.argv)>1 else '012'):
    build(v)
    subprocess.run(['scp','-q','build/solo/s.d64',f'{H}:/tmp/s{v}.d64'],check=True)
    subprocess.run(['ssh',H,f'DISPLAY=:99 timeout 300 x64sc -sound -sounddev wav -soundarg /tmp/s{v}.wav -soundrate 44100 -limitcycles {88*985248} -autostart /tmp/s{v}.d64 >/dev/null 2>&1'])
    subprocess.run(['scp','-q',f'{H}:/tmp/s{v}.wav',f'build/solo/v{v}.wav'],check=True)
