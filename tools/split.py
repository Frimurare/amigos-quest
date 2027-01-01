"""The program has two parts: from $0801, and $4c00-$4fff which is loaded together with the sprites (sp).
The backyard code at $b000 is packed with its levels (tools/pack.py yard, after this)."""
import re
L={m[1]:int(m[2],16) for m in re.finditer(r'(\w+)\s*=\s*\$([0-9a-f]+)',open('build/labels.txt').read())}
b=open('build/amigo.prg','rb').read(); a=0x801
extra=b[2+0x4c00-a:2+L['extraend']-a].ljust(0x400,b'\0'); assert len(extra)==0x400
import sys; sys.path.insert(0,'tools')
from pack import pack
sp=pack(extra+open('build/sprites.bin','rb').read()); open('build/sp.bin','wb').write(sp); assert 0x9000+len(sp)<0xb000; print('sprites and the extra part packed',len(sp))
open('build/yard.bin','wb').write(b[2+0xb000-a:2+L['yardend']-a])
open('build/amigo.prg','wb').write(b[:2+L['mainend']-a]); print('program ends at $%04x (limit $3700), extra part at $%04x (limit $5000), backyard at $%04x (limit $c000)'%(L['mainend'],L['extraend'],L['yardend']))
