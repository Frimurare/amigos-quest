"""Level 5: Ulf's square hot tub, cut open. Amigo starts on the rim, jumps in and swims. Green light, bubbles."""
import random
from c64pic import Pic
from level import *
N=13                                              # light green
BANDS=[(0,K,DG,O),(2,Y,DG,O),(8,G,DG,N)]
p=Pic(BANDS,hires_rows=(0,1)); L=Level(p,6,'hottub'); r=p.rect; q=random.Random(22)
L.split=113; L.water=54
# ---- yellow brick wall, glass veranda, folded black cover at the far edge
for row in range(2,7):
    r(0,row*8+7,320,1,O)
    for x in range(0,320,16): r(x+(8 if row%2 else 0),row*8,2,7,O)
r(184,16,136,40,DG)                               # glass, dark inside
for x in (184,224,264,304): r(x,16,8,40,W); r(x,16,2,40,DG)
r(184,32,136,8,W); r(184,39,136,1,DG); r(184,32,136,1,DG)
for x,y,w,h in ((200,44,12,12),(204,40,4,4),(240,48,20,2),(242,50,2,6),(256,50,2,6),(276,22,8,10),(208,18,2,6)): r(x,y,w,h,O)   # warm shapes inside
r(0,56,320,8,DG)
r(64,56,192,7,K); r(66,57,188,1,DG); r(160,56,2,7,DG)
# ---- water: light from the lamp, dashes of light
tiles=[[(q.randrange(3)*2,q.randrange(8),q.choice((2,4))) for _ in range(q.choice((0,0,1,1,2)))] for _ in range(12)]
for c in range(40):
    for row in range(9,23):
        for x,y,w in q.choice(tiles): r(c*8+x,row*8+y,w,1,N)
# moving chars
code={'.':0,'D':1,'L':2,'W':3}; col={'D':DG,'L':N,'W':W}
RA=["..W.",".W.W","..W.","....","W...","....","..L.",".L.L","..L.","....",".W..","W.W.",".W..","...L","....","L..."]
RB=["....","..W.","....","....","L...","....","....","...W","....",".L..","....","....","W...","....","..L.","...."]
SU=["WWLL","LWWW","..LL","L...",".L..","....","..L.","...."]
def enc(t): return bytes(sum(code[ch]<<(6-2*i) for i,ch in enumerate(z)) for z in t)
L.ring=[enc(RA[:8]),enc(RA[8:]),enc(RB[:8]),enc(RB[8:]),enc(SU)]
def tile(c,row,t):
    r(c*8,row*8,8,8,G)
    for y,z in enumerate(t):
        for i,ch in enumerate(z):
            if ch in col: r(c*8+i*2,row*8+y,2,1,col[ch])
for c in range(40): tile(c,8,SU)
for c,ring,o in ((12,RA,0),(13,RA,1),(15,RB,0),(24,RB,1),(26,RA,1),(27,RA,0)):
    for row in range(9,22): tile(c,row,ring[:8] if (row+o)%2 else ring[8:])
# ---- lamp in the far wall
def disc(cx,cy,ry,k):
    for y in range(cy-ry,cy+ry):
        for x in range(cx-ry-2,cx+ry+2,2):
            if ((x+1-cx)**2+(y+.5-cy)**2)**.5<ry: r(x,y,2,1,k)
disc(160,140,22,N); disc(160,140,12,DG); disc(160,140,10,W)
for y in range(118,162,2):
    for x in range(136,186,4):
        if ((x-160)**2+(y-140)**2)>250 and p.p[y][x]==N: r(x,y,2,1,G)
# ---- the shell: dark marble with light edges
def marble(x,y,w,h):
    r(x,y,w,h,DG); r(x,y,w,1,N)
def veins(c0,c1,r0,r1,k=K):
    vt=[[(0,1,4),(4,2,2),(6,3,2)],[(0,3,2),(2,4,4),(6,5,2)],[],[],[(2,6,4)],[(0,5,2),(2,6,2)]]
    for c in range(c0,c1):
        for row in range(r0,r1):
            for x,y,w in q.choice(vt): r(c*8+x,row*8+y,w,1,k)
for a,b in ((0,8),(32,40)):
    marble(a*8,64,64,13); veins(a,b,8,9); r(a*8,77,64,1,K)
for a in (0,304): r(a,78,16,50,DG)
r(16,78,2,50,N); r(302,78,2,50,N)
for a,b in ((0,10),(30,40)): marble(a*8,128,80,56); veins(a,b,17,23)
r(80,129,2,55,N); r(238,129,2,55,N)
marble(0,184,320,16); r(0,184,82,1,DG); r(238,184,82,1,DG); veins(0,40,23,25)
r(144,185,32,7,K)                                 # drain
for x in range(146,176,4): r(x,186,2,5,DG)
# jets where the bubbles come from
for c in (12,15,24,26):
    w=16 if c in(12,26) else 8
    r(c*8,176,w,8,DG); r(c*8,176,w,2,N); r(c*8+2,179,w-4,2,K)
# a swollen tin of surstromming, that is where the fish come from
r(272,112,32,16,DG); r(274,113,28,14,R); r(276,111,24,1,DG); r(276,112,24,2,N); r(276,125,24,2,N)
for x,y,w in ((284,119,10),(282,120,14),(284,121,10),(280,118,2),(280,119,2),(280,121,2),(280,122,2)): r(x,y,w,1,N)
# rubber duck on the surface
for y in range(64,72):
    for x in range(208,240):
        if p.p[y][x]==W: p.p[y][x]=N
DUCK=["......DDDD......",".....DYYYYD.....","....DYYKYYDOO...","....DYYYYYDOOO..","....DYYYYYD.....","D...DYYYYD......","DD..DYYYYYDDD...","DYDDYYYYYYYYYD..",
      "DYYYYYYYYYYYYD..","DYYYYYYYYYYYYD..",".DYYYYYYYYYYD...","..DYYYYYYYYD....","...DDDDDDDD....."]
for j,z in enumerate(DUCK):
    for i,ch in enumerate(z):
        if ch!='.': r(208+i*2,56+j,2,1,{'D':DG,'Y':Y,'K':DG,'O':O}[ch])
r(0,63,208,1,DG); r(240,63,80,1,DG)
L.bone(4,14,DG); L.bone(32,11,DG); L.bone(17,21,DG); L.bone(21,11,DG); L.ball(17,4,DG)
L.stand(8,0,8,2); L.stand(8,32,40,2); L.stand(23,0,40,2)
for row in range(16,23): L.stand(row,0,10,3); L.stand(row,30,40,3)
for row in range(9,16): L.stand(row,0,2,3); L.stand(row,38,40,3)
L.stand(9,0,7,3); L.stand(9,33,40,3)
L.fish(230,84,24,270); L.fish(100,138,86,206)
L.guest=4; L.mux=173; L.slots=[2,10,8,4]; L.guests=[(200,155,126,163,0),(270,92,62,100,0)]     # two red ones: in the deep and at the top
L.write(BANDS[1][1:],BANDS[2][1:],(14,8))
