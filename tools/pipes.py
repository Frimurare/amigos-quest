"""Levels 7-10: below the bubbles, two levels of pipes, and the crab at the last jet. All under water, walls = attribute 3.
Start with everything solid, cut out the water, then draw the walls from the distance to the water."""
import random,math
from c64pic import Pic
from level import *
N=13
code={'.':0,'D':1,'L':2,'W':3}
RA=["..W.",".W.W","..W.","....","W...","....","..L.",".L.L","..L.","....",".W..","W.W.",".W..","...L","....","L..."]
RB=["....","..W.","....","....","L...","....","....","...W","....",".L..","....","....","W...","....","..L.","...."]
SU=["....","LL..","....","....","..LL","....","....","...."]             # a slow stream
SHUT=["DDDDDDDD","D..DD..D","D..DD..D","DDDDDDDD","DDDDDDDD","D..DD..D","D..DD..D","DDDDDDDD"]*2
OPEN=["DDDDDDDD","DWDDDWDD","DWWDDWWD","DDWWDDWW","DDWWDDWW","DWWDDWWD","DWDDDWDD","DDDDDDDD"]*2
def enc(t): return bytes(sum(code[ch]<<(6-2*i) for i,ch in enumerate(z)) for z in t)
def four(t): return [enc([z[a:a+4] for z in t[b:b+8]]) for b in(0,8) for a in(0,4)]
class Water:
    def __init__(s,n,name,bg,light,theme,seed):
        s.bg,s.light,s.theme=bg,light,theme; s.B=[(0,K,DG,O),(2,bg,DG,light),(23,bg,DG,light)]
        s.p=Pic(s.B,hires_rows=(0,1)); s.L=Level(s.p,n,name); s.r=s.p.rect; s.q=random.Random(seed)
        s.L.water=1; s.L.ring=[enc(RA[:8]),enc(RA[8:]),enc(RB[:8]),enc(RB[8:]),enc(SU)]+four(SHUT)+four(OPEN)
        s.wet=[[False]*40 for _ in range(25)]; s.busy=set()
    def cut(s,c0,r0,c1,r1):                       # water in columns c0-c1, rows r0-r1, ends included
        for row in range(r0,r1+1):
            for c in range(c0,c1+1): s.wet[row][c]=True
    def walls(s):
        q=s.q; col={'D':DG,'L':s.light,'W':W}
        foam=[[(q.randrange(4)*2,q.randrange(8),2,q.choice((DG,s.light if s.theme=='marble' else O))) for _ in range(5)] for _ in range(8)]
        vein=[[(0,1,4),(4,2,2),(6,3,2)],[(0,3,2),(2,4,4),(6,5,2)],[],[],[(2,6,4)],[(0,5,2),(2,6,2)]]
        tiles=[[(q.randrange(3)*2,q.randrange(8),q.choice((2,4))) for _ in range(q.choice((0,0,0,1,1)))] for _ in range(9)]
        for row in range(2,25):
            for c in range(40):
                X,Y0=c*8,row*8
                if s.wet[row][c]:
                    s.r(X,Y0,8,8,s.bg)
                    for x,y,w in q.choice(tiles): s.r(X+x,Y0+y,w,1,s.light)
                    continue
                s.L.attr[row*40+c]=3
                near=[(cc,rr) for rr in range(row-1,row+2) for cc in range(c-1,c+2) if 0<=cc<40 and 2<=rr<25 and s.wet[rr][cc]]
                if not near:
                    if s.theme=='pipe':                 # yellow foam between the pipes, like in the real one
                        s.r(X,Y0,8,8,Y)
                        for x,y,w,k in q.choice(foam): s.r(X+x,Y0+y,w,1,DG)
                    else:
                        s.r(X,Y0,8,8,DG)
                        for x,y,w in q.choice(vein): s.r(X+x,Y0+y,w,1,K)
                    continue
                for y in range(8):
                    for x in range(0,8,2):
                        px,py=X+x+1,Y0+y+.5
                        d=min(math.hypot(max(cc*8-px,0,px-cc*8-8),max(rr*8-py,0,py-rr*8-8)) for cc,rr in near)
                        if s.theme=='pipe': k=DG if d<1.1 else W if d<3.1 else s.light if d<6 else DG
                        else: k=s.light if d<1.1 else DG
                        s.r(X+x,Y0+y,2,1,k)
    def tile(s,c,row,t):
        s.r(c*8,row*8,8,8,s.bg)
        for y,z in enumerate(t):
            for i,ch in enumerate(z):
                if ch!='.': s.r(c*8+i*2,row*8+y,2,1,{'D':DG,'L':s.light,'W':W}[ch])
    def column(s,c,r0,r1,ring,o=0):               # bubbles from a jet
        for row in range(r0,r1+1): s.tile(c,row,ring[:8] if (row+o)%2 else ring[8:])
    def stream(s,row,c0,c1):
        for c in range(c0,c1+1): s.tile(c,row,SU)
    def way_out(s,c,r0,r1,side):                  # grating in the two columns c,c+1; side = where Amigo comes from
        for row in range(r0,r1+1):
            for i in(0,1):
                k=((row-r0)%2)*2+i; s.tile(c+i,row,[z[(k%2)*4:(k%2)*4+4] for z in SHUT[k//2*8:k//2*8+8]]); s.L.attr[row*40+c+i]=3
        mid=(r0+r1+1)*4
        s.L.exit=((c*4-5) if side=='left' else (c*4+8+5) if side=='right' else c*4+4, mid if side in('left','right') else mid+(14 if side=='below' else -14))
    def jet(s,c,row,n=1): s.r(c*8,row*8,n*8,8,DG); s.r(c*8,row*8,n*8,2,s.light); s.r(c*8+2,row*8+3,n*8-4,2,K)
    def tin(s,x,y):
        r=s.r; r(x,y,32,16,DG); r(x+2,y+1,28,14,R); r(x+4,y+1,24,1,s.light); r(x+4,y+14,24,1,s.light)
        for a,b,w in ((12,7,10),(10,8,14),(12,9,10),(8,6,2),(8,7,2),(8,9,2),(8,10,2)): r(x+a,y+b,w,1,s.light)
    def finish(s,x,row):
        s.L.write(s.B[1][1:],s.B[2][1:],(x,row))

# ---- level 7: below the bubbles
g=Water(7,'below',G,N,'marble',6)
g.cut(2,3,37,8); g.cut(2,9,9,21); g.cut(15,3,24,21); g.cut(30,9,37,21); g.cut(2,17,37,21)
g.walls()
g.column(17,5,20,RA); g.column(18,5,20,RA,1); g.column(22,5,20,RB); g.column(4,10,20,RB,1); g.jet(17,21,2); g.jet(22,21); g.jet(4,21)
g.tin(272,160)
g.way_out(36,10,13,'left')
g.L.bone(5,12,DG); g.L.bone(3,4,DG); g.L.bone(33,4,DG); g.L.bone(19,12,DG); g.L.bone(12,19,DG)
g.L.fish(80,34,20,270,14,150,7); g.L.fish(200,140,24,240,14,170,7)
g.L.guest=4; g.L.mux=150; g.L.slots=[2,10,8,4]; g.L.guests=[(272,150,106,163,0),(24,60,26,74,0)]     # red fish: one below, one above
g.finish(140,6)
# ---------------------------------------------------------------- level 7: the pipes
g=Water(8,'pipes1',C,LG,'pipe',7)
g.cut(0,3,31,7); g.cut(26,3,31,14); g.cut(4,10,37,14); g.cut(4,10,9,22); g.cut(4,18,39,22)
g.walls()
g.stream(5,1,24); g.stream(12,11,24); g.stream(20,11,35)
g.way_out(38,18,22,'left')
g.L.bone(14,4,DG); g.L.bone(34,12,DG); g.L.bone(6,16,DG); g.L.bone(22,21,DG)
g.L.fish(190,35,70,210,B,150,0); g.L.fish(60,91,48,240,B,170,0)
g.L.guest=3; g.L.mux=170; g.L.slots=[2,4,8,10]; g.L.guests=[(80,144,76,170,15),(280,145,196,280,15)]     # bacteria in the lowest pipe
g.finish(10,7)
# ---------------------------------------------------------------- level 8: up and down the pipes
g=Water(9,'pipes2',C,LG,'pipe',8)
g.cut(0,18,11,22); g.cut(6,3,11,22); g.cut(6,3,22,7); g.cut(17,3,22,22); g.cut(17,18,33,22); g.cut(28,3,33,22); g.cut(28,3,39,7); g.cut(17,11,25,14)
g.walls()
g.column(7,8,21,RA); g.column(20,8,17,RB); g.column(32,8,21,RA,1); g.jet(7,22); g.jet(32,22)
g.stream(5,12,18); g.stream(20,22,27)
g.way_out(38,3,7,'left')
g.L.bone(8,12,DG); g.L.bone(14,3,DG); g.L.bone(23,12,DG); g.L.bone(25,21,DG); g.L.bone(29,12,DG)
g.L.fish(120,35,50,156,B,180,0); g.L.fish(190,155,138,244,B,190,0)
g.L.guest=3; g.L.mux=150; g.L.slots=[2,10,8,4]; g.L.guests=[(226,111,224,248,7),(150,62,136,160,7)]     # one in each shaft
g.finish(4,22)
# ---------------------------------------------------------------- level 9: the crab
g=Water(10,'crab',G,N,'marble',9)
g.cut(2,3,37,22); g.walls()
def rock(c0,r0,c1,r1):
    for row in range(r0,r1+1):
        for c in range(c0,c1+1): g.wet[row][c]=False
rock(2,12,7,13); rock(32,12,37,13); rock(16,9,23,10); g.L.attr=[0]*1000; g.walls()
for c,o in ((18,0),(19,1),(20,0),(21,1)): g.column(c,12,21,RA,o)
g.jet(18,22,4); g.column(5,15,21,RB); g.column(34,15,21,RB,1); g.jet(5,22); g.jet(34,22)
g.way_out(19,3,4,'below')
g.L.bone(4,10,DG); g.L.bone(33,10,DG); g.L.bone(9,5,DG); g.L.bone(28,5,DG)
g.L.crab(200,163,18,278,7); g.L.fish(60,42,24,270,14,150,7)     # between the grating and the rock
g.finish(20,6)
