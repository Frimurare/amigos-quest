"""The labels of the main program for src/cellar.asm, which is assembled by itself -> build/cellmain.inc"""
import re
own={'i','r','c'}        # loop counters
for f in ('src/cellar.asm','src/ylib.asm','src/night.asm','build/hot.inc','build/drum.inc','build/cell_frames.inc'):
    own|=set(re.findall(r'^([A-Za-z_]\w*)',open(f).read(),re.M))
o=''
for m in re.finditer(r'^\s*(\w+)\s*=\s*(\S+)',open('build/labels.txt').read(),re.M):
    a=int(m[2].lstrip('$'),16) if m[2].startswith('$') else None
    if m[1] in own or a is None or (0xb000<=a<0xc000 and m[1]!='OVL'): continue
    o+=f'{m[1]} = {m[2]}\n'
open('build/cellmain.inc','w').write(o)
