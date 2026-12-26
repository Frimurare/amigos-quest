"""Pixel Breeze by manvarg -> tables for src/breeze.asm (the ending). A waltz: 73 bars of 3 pulses, 6 half pulses a bar, about 157 pulses a minute, slower from 66 s on.
Every pulse of the recording is followed (beats.py -> pulses.npy); the short notes swing, two thirds and one third.
Needs q.py, bp/*.csv (basic-pitch on the separated parts). usage: make.py out.inc"""
from q import *
import sys
g=np.load('pulses.npy'); BARS=73
d=np.diff(g); k=np.exp(-.5*(np.arange(-4,5)/1.5)**2); d=np.convolve(np.pad(d,4,'edge'),k/k.sum(),'valid')      # even out the jitter of the measurement
while len(d)<BARS*3+2: d=np.append(d,d[-1]*1.02)
G=np.concatenate([[g[1]-d[0]],g[1]-d[0]+np.cumsum(d)])
def hs(s):
    i=int(np.searchsorted(G,s))-1
    if not 0<=i<len(G)-1: return -99
    f=(s-G[i])/(G[i+1]-G[i]); return (i-1)*2+(0 if f<.38 else 1 if f<.85 else 2)
CH={'G':(7,11,2),'C':(0,4,7),'D':(2,6,9),'Em':(4,7,11),'Am':(9,0,4),'Bm':(11,2,6),'E':(4,8,11),'A':(9,1,4),'B':(11,3,6),'F#':(6,10,1)}
chords=[]
for bar in range(BARS):
    c=np.zeros(12); a,z=G[1+bar*3],G[4+bar*3]
    for r,w in((b,2.),(t,1.)):
        for s,e,m,v in r:
            d=min(e,z)-max(s,a)
            if d>0: c[m%12]+=d*v*w
    sc={k:c[list(x)].sum()+.7*c[x[0]]-.5*np.delete(c,list(x)).sum() for k,x in CH.items()}; chords.append(max(sc,key=sc.get))
from lead2 import *
for k,v in FIX.items(): chords[k]=v
lead,v2,add=lead2(G,hs,BARS,chords,CH); print('ornaments added',add)
lead[72:78]=[80,0,76,0,71,0]        # bar 12 as bar 44, the same music
if not lead[0]: lead[0]=255
lead[71*6:]=[79,0,62,59,67,0,0,0,0,0,255,255]      # the last notes, read off the recording
# a rest after six half pulses without a new note
run=0
for i,x in enumerate(lead):
    run=run+1 if x==0 else 0
    if run>5: lead[i]=255
bass=[]
for i in range(BARS*6):
    c=[(v*(e-s)**.3-(8 if m>45 else 0),m) for s,e,m,v in b if hs(s)==i and 28<=m<=50 and v>=(75 if i%2 else 50)]
    bass.append(max(c)[1] if c else 0 if i%6 or not bass else 255 if i//6 in range(29,32) or i//6 in range(45,48) or i//6 in range(57,63) or i//6>=70 else 0)
bass[0]=43; bass[70*6]=35; bass[71*6]=43; bass[72*6]=31
for i in range(1,len(bass),2):                                             # short bass notes only where they are strong
    if 0<bass[i]<255 and max((v for s,e,m,v in b if hs(s)==i),default=0)<88: bass[i]=0
for i in range(1,len(bass)):                                               # the bar begins on the root when the bass came a little early or not at all
    if i%6==0 and bass[i]==0 and bass[i-1]==0 and bass[i-2]==0: r=CH[chords[i//6]][0]; bass[i]=r+36 if r<7 else r+24
F=985248/(63*312); ts=[]
for i in range(BARS*3): ts+=[G[i+1],G[i+1]+(G[i+2]-G[i+1])*2/3]
ts=np.round((np.array(ts+[G[BARS*3+1]])-G[1])*F).astype(int); dur=np.diff(ts); print('frames',dur.min(),dur.max(),'drift from the recording',round(float(np.abs(G[1:BARS*3+1]-g[1:BARS*3+1][:len(G)-1] if len(g)>BARS*3 else 0).max()*1000)),'ms')
# more bass (Ulf): every bar begins with one, and a bar with nothing more gets the fifth on the third pulse
for bar in range(BARS-1):
    r=CH[chords[bar]][0]; r=r+36 if r<7 else r+24; i=bar*6
    if not 0<bass[i]<255: bass[i]=r
    if not any(0<x<255 for x in bass[i+1:i+6]): bass[i+4]=r+7 if r+7<=45 else r-5
# drums: 1 kick, 2 snare, 3 hat. boom - tish - tish, a small roll every eighth bar, only hats in the quiet bars, nothing at the end
quiet=set(range(29,32))|set(range(46,48))|set(range(60,63)); drum=[]
for bar in range(BARS):
    d=[1,0,3,0,2,0] if bar not in quiet else [3,0,3,0,3,0]
    if bar%2 and bar not in quiet: d[5]=3
    if bar%8==7: d=[1,0,2,3,2,2]
    if bar in (31,47,62): d=[3,0,2,0,2,2]
    if bar==70: d=[1,0,3,0,3,0]
    if bar>70: d=[1 if bar==71 else 0]+[0]*5
    drum+=d
import os
# voice 3: the chord, broken, as in version 2; never a half tone from the melody
voic=lambda c: sorted(min(m for m in range(55,67) if m%12==x) for x in CH[c]); box=[]; now=0
for i in range(BARS*6):
    now=lead[i] if 0<lead[i]<255 else now if lead[i]==0 else 0; v=voic(chords[i//6]); w=[0,2,1,2,1,2][i%6]
    o=[v[w],v[(w+1)%3],v[(w+2)%3]]; box.append(next((x for x in o if not now or (now-x)%12 not in(1,11)),o[0]) if i<71*6+5 else 0)
if os.environ.get('LOW'):                                                  # melody and second voice an octave down
    lead=[x-12 if 0<x<255 else x for x in lead]
f=[round(440*2**((m-69)/12)*16777216/985248) for m in range(24,97)]
line=lambda n,b:''.join(f'{n if i==0 else "":8}!byte '+','.join(map(str,b[i:i+16]))+'\n' for i in range(0,len(b),16))
enc=lambda v:[x if x in(0,255) else x-23 for x in v]
names=sorted(set(chords)); voic=lambda c: sorted(min(m for m in range(55,67) if m%12==x) for x in CH[c])
o='; made by tools/breeze/make.py\n'+f'PBARS   = {BARS}\n'+line('p_lo',[0]+[x&255 for x in f])+line('p_hi',[0]+[x>>8 for x in f])
o+=line('p_dur',list(dur))+line('p_lead',enc(lead))+line('p_bass',enc(bass))+line('p_box',enc(box))+line('p_drum',drum)+line('p_ch',[names.index(c) for c in chords])
for k in range(3): o+=line(f'p_n{k}',[voic(c)[k]-23 for c in names])
open(sys.argv[1],'w').write(o); print(len(o),'notes',sum(0<x<255 for x in lead),sum(0<x<255 for x in bass),' '.join(chords))
