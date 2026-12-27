"""Sprites of the shrimp tank: flatworms (planaria), big and small, the glass cleaner (double size), the one-eyed cyclops of the cave, the dragonfly nymph and its
harpoon. In the place of the crab, frames 144 and on, see src/aqua.asm."""
from sprites import *
from sprites import wide as dbl
N0=144; NMAX=36; FR=[]; NAMES={}
def add(name,frames): NAMES[name]=N0+len(FR); FR.extend([list(f)+[0]*(64-len(f)) for f in frames])
pad=lambda rows,top=0: ["............"]*top+[z.ljust(12,'.') for z in rows]+["............"]*(21-top-len(rows))
one=lambda rows: multi(norm(dbl(rows)))
both=lambda *v: [one(w) for z in v for w in (z,[y[::-1] for y in z])]
W1=[".........g..","..ggg...ggg.",".gwwgg.gg.gg","ggwwwwgggggg","gg.ggwwgg.gg","g...gggg.gg.","......g..g.."]
W2=[".........g..","........ggg.","g......gg.gg","gg.ggggggggg","ggwwwwwgg.gg",".gwwgggg.gg.","..ggg....g.."]
S1=["......g.","..g..ggg",".gwggg.g","gg.ggggg",".....gg."]; S2=["......g.","g....ggg","gg.ggg.g",".gwggggg","..g..gg."]
add('WORM',both(pad(W1,7),pad(W2,7))); add('SMALL',both(pad(["."*2+z for z in S1],8),pad(["."*2+z for z in S2],8)))
CL=["..gggggggg..",".gwwwwwwggg.",".gwgggggggg.","gwgggggggggg","gwgg....gggg","ggg......ggg","ggg......ggg","ggg......ggg","ggg......ggg","gggg....gggg","gggggggggggg","gggggggggggg",".gggggggggg.",".gggggggggg.","..gggggggg..","..wwwwwwww..","..w.ww.ww...","..w.ww.ww..."]
add('CLEAN',[one(pad(CL,1))])
C1=["......ggg...",".....g...g..","gg.gggggg...",".gggggwwgg..","ggggggwppg..",".gggggwwgg..","gg.gggggg...",".....g...g..","......ggg..."]
C2=["....gggg....","gg.g........",".gggggggg...","..ggggwwgg..",".gggggwppg..","..ggggwwgg..",".gggggggg...","gg.g........","....gggg...."]
add('CYC',both(pad(C1,6),pad(C2,6)))
TOP=["........................"]*4
N1=["...............ggggg....","......ggggg...gwwwwgg...",".g.ggKggKggg.ggwKKwggg..","..gggKggKggKggggKKwgggg.","gwgggKggKggKggggwwggggg.","..gggKggKggKgggggggggwww",".g.ggKggKggg.gggggwwww..","......ggggg...ggggg....."]
LA=["....g.gg..gg.ggggwwww...","...g..g...g...g..gg.....","..g..g....g....g........",".gg..gg...gg...gg......."]
LB=["....g.gg..gg.ggggwwww...","....g..g...g.g...gg.....","...g....g..g..g.........","..gg....gg.gg..gg......."]
def nym(legs): return edge48(dbl(TOP+N1+legs+["........................"]*(21-16)))
def four(v): return [k for a in (0,24) for h in [[z[a:a+24] for z in v]] for k in (black(h),multi(h))]
n1,n2=nym(LA),nym(LB); f=[four(w) for v in (n1,n2) for w in (v,[z[::-1] for z in v])]
add('NYMPH',[k for z in f for k in z]); add('NDEAD',four(n1[::-1]))
ARM=[".........ww.","........ww.w","ggggggggw...","ggggggggw...","........ww.w",".........ww."]
add('ARM',both(pad(ARM,7)))
assert len(FR)<=NMAX and all(len(z)==64 for z in FR),len(FR)
if __name__=='__main__':
    from pack import pack
    b=b''.join(bytes(z) for z in FR); open('../build/aqua_spr.bin','wb').write(b); print('tank sprites',len(FR),'frames, packed',len(pack(b)))
    open('../build/aqua_frames.inc','w').write(''.join(f'F_{k} = {v}\n' for k,v in NAMES.items()))
    im=Image.new('RGB',(320,120),PAL[6]); im.paste(PAL[9],(0,60,320,120))
    def dr(fr,x,y,h,own,m=1):
        for r in range(21*m):
            for i in range(24*m):
                a,b_=r//m,i//m; v=fr[a*3+b_//8]; c=(0 if v>>(7-b_%8)&1 else None) if h else {0:None,1:1,2:own,3:10}[v>>(6-(b_%8)//2*2)&3]
                if c is not None: im.putpixel((x+i,y+r),PAL[c])
    for n in range(8): dr(FR[n],n*26,2,0,15)
    dr(FR[8],212,2,0,3,2)
    for n in range(4): dr(FR[9+n],n*26,30,0,3)
    for n in range(5):
        k=13+4*n; x=2+n*54; dr(FR[k+1],x,64,0,5); dr(FR[k+3],x+24,64,0,5); dr(FR[k],x,64,1,0); dr(FR[k+2],x+24,64,1,0)
    for n in (0,1): dr(FR[33+n],2+30*n,92,0,8)
    im.resize((1280,480),0).save('../build/aqua_spr.png')
