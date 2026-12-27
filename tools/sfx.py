"""Sound effects drawn frame by frame (50 a second), voice 3: Amigo's bark, a proper fart, bubbles and swimming strokes under water. -> build/sfx.inc"""
import random
q=random.Random(5)
N,P,T,S=0x81,0x41,0x11,0x21                        # noise, pulse, triangle, saw
BARK=[(900,N),(170,S),(290,S),(430,S),(470,S),(390,S),(280,S),(190,S),(130,S),(95,S),(150,S),(80,S),(120,S),(65,S)]     # blo-orp
def fart():
    o=[(1500,N)]
    for i in range(26):
        h=105-48*(i/25)**.7; h*=(.8,1.18,.92,1.25,.86)[i%5]*q.uniform(.95,1.05)            # flutters and sinks
        o.append((q.choice((700,1000)),N) if i in (6,11,13,18,22) else (h,S))
    return o+[(64,S),(0,S),(82,S),(98,S),(0,S),(118,S)]                                    # and the last little one
def bubbles():
    o=[]
    for b in (210,300,250,380,310,470,390,600):
        o+=[(b*1.32**k,T) for k in range(4)]+([(0,0x10)] if b<350 else [])
    return o
STROKE=[(h,N) for h in (260,420,640,820,760,620,500,400,320,250,200,160)]                    # water rushing past, one for each stroke
FX=[(1,BARK),(15,STROKE),(13,bubbles()),(14,fart())]
if __name__=='__main__':
    hi,lo,w=[],[],[]; o='; made by tools/sfx.py\n'
    for n,f in FX:
        o+=f'FX{n} = {len(hi)+1}\nFX{n}L = {len(f)}\n'
        for h,x in f: v=min(65535,round(h*16777216/985248)); hi.append(v>>8); lo.append(v&255); w.append(x)
    for k,z in (('fx_hi',hi),('fx_lo',lo),('fx_w',w)):
        for i in range(0,len(z),20): o+=(k if i==0 else '').ljust(8)+'!byte '+','.join(map(str,z[i:i+20]))+'\n'
    open('../build/sfx.inc','w').write(o); print('effects',len(hi),'frames')
