"""Sprites of the living room group: rats of the usual size (two layers, like the mice), a glowing ember. In the place of the crab ($6400, frame 144 and on), see src/living.asm."""
from sprites import *
N0=144; NMAX=36; FR=[]; NAMES={}
def add(name,frames): NAMES[name]=N0+len(FR); FR.extend([list(f) for f in frames])
two=lambda rows: [black(rows)+[0],multi(rows)+[0]]
RAT=["............gg..........","pp..........ggppgg......","pp......gggggggggggg....","pp....gggggggggggg##gg..","..pp..gggggggggggggggggg","..ppggggggggggggggggggpp","....ggggggggggggggggww..","....ggggggwwwwwwwwgg...."]
L1=["....gggg......gggg......","....pp..pp......pp......"]
L2=["......gg....gggg........","......pppp....pp........"]
top=["."*24]*11
r1=edge(norm(top+RAT+L1)); r2=edge(norm(top+RAT+L2)); dead=edge(norm(top+(RAT+L1)[::-1]))
add('RAT',[f for v in (r1,r2,dead) for w in (v,flip(v)) for f in two(w)])
D=lambda rows,t: norm(["."*24]*t+[''.join(c*2 for c in z).ljust(24,'.') for z in rows])
add('EMBER',[multi(D(["......g.","....g...",".....gg.","....gwwg","...gwwwg","...gwwg.","....gg.."],14))+[0],multi(D(["...g....",".....g..","....gg..","...gwwg.","...gwwwg","....gwwg","....gg.."],14))+[0]])
def helmet():                                       # a glass ball for the moon
    g=[['.']*24 for _ in range(21)]
    for y in range(21):
        for x in range(24):
            d=((x+.5-11)/10.5)**2+((y+.5-11.5)/9.5)**2
            if .8<d<=1.02: g[y][x]='#'
    for x,y in ((5,7),(5,8),(6,6),(7,5),(6,7),(11,1),(11,0),(10,0),(12,0)): g[y][x]='#'
    return [''.join(z) for z in g]
add('HELM',[black(helmet())+[0]])
assert len(FR)<=NMAX
if __name__=='__main__':
    from pack import pack
    b=b''.join(bytes(f) for f in FR); open('../build/liv_spr.bin','wb').write(b); print('living room sprites',len(FR),'frames, packed',len(pack(b)))
    open('../build/liv_frames.inc','w').write(''.join(f'F_{k} = {v}\n' for k,v in NAMES.items()))
    im=Image.new('RGB',(28*8,24),PAL[15])
    def dr(fr,n,h,own):
        for r in range(21):
            for i in range(24):
                v=fr[r*3+i//8]; c=(0 if v>>(7-i%8)&1 else None) if h else {0:None,1:1,2:own,3:10}[v>>(6-(i%8)//2*2)&3]
                if c is not None: im.putpixel((n*28+2+i,1+r),PAL[c])
    for n in range(6): dr(FR[2*n+1],n,0,9); dr(FR[2*n],n,1,0)
    for n in (6,7): dr(FR[12+n-6],n,0,8)
    im.resize((im.width*6,im.height*6),0).save('../build/liv_spr.png')
