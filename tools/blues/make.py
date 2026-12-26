"""Bark Bit Blues -> tables for src/blues.asm (title tune). 72 bars, 8 half beats a bar, swung."""
from score import *
import sys
lead=[];
for i,x in enumerate(L):
    if x: lead.append(x[1]); end=i+max(1,round(x[2]/P*2))
    else: lead.append(0 if lead and i<end else 255) if i and any(L[:i]) else lead.append(255)
bass=[]; end=0
for i,x in enumerate(B):
    if x: bass.append(x[1]); end=i+max(1,min(3,round(x[2]/P*2)))
    else: bass.append(0 if i<end else 255)
# where the band plays the riff together, the lead doubles it two octaves up
for bar in (7,15,31,38,39,47,55,62,63,67,70,71):
    s=bar*8
    for k in range(8):
        if L[s+k] is None or bar in(39,63,71): lead[s+k]=bass[s+k]+24 if 0<bass[s+k]<255 else bass[s+k] if L[s+k] is None else lead[s+k]
fix={1:'Am',9:'Am',15:'Am',17:'Am',19:'Am',5:'Dm',7:'E',13:'G',65:'Am',62:'Em',45:'G'}
CH['Em']=(4,7,11)
ch=[fix.get(i,c) for i,c in enumerate(chords)]
half=[(c,'E' if i in(39,63,71) else c) for i,c in enumerate(ch)]
names=sorted({c for h in half for c in h})
def voic(c): return [min(m for m in range(57,69) if m%12==x) for x in CH[c]]
dr=[]
for bar in range(BARS):
    d=drum[bar] if bar<71 else 'KKSS'
    p=[0]*8
    for i,x in enumerate(d): p[i*2]={'K':1,'S':2,'h':3,'.':0}[x]
    if bar in(0,1,2,3) or (bar>=8 and d.count('h')>=2): p[3]=p[7]=3          # swung hat: ding, ding-a
    if bar in(7,15,23,31,47,61,67): p[7]=2; p[5]=2
    if bar in(39,55,63,71): p[1]=p[5]=0; p[7]=2
    dr+=p
f=[round(440*2**((m-69)/12)*16777216/985248) for m in range(24,97)]
line=lambda n,b:''.join(f'{n if i==0 else "":8}!byte '+','.join(map(str,b[i:i+16]))+'\n' for i in range(0,len(b),16))
enc=lambda v:[x if x in(0,255) else x-23 for x in v]               # 1 = C1, 0 = go on, 255 = silence
o='; made by tools/blues/make.py\n'+line('bnlo',[0]+[x&255 for x in f])+line('bnhi',[0]+[x>>8 for x in f])
o+=line('b_lead',enc(lead))+line('b_bass',enc(bass))+line('b_drum',dr)+line('b_ch',[names.index(c) for h in half for c in h])
for k in range(3): o+=line(f'b_n{k}',[voic(c)[k]-23 for c in names])
open(sys.argv[1],'w').write(o)
if __name__=='__main__': print(len(lead),len(bass),len(dr),names)
