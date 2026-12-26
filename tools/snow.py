"""Level 11: out of the tub, into the garden behind the house. Night, snow, and a drift that only the snowblower gets through."""
import random,math
from c64pic import Pic
from level import *
LB=14
BANDS=[(0,K,DG,O),(2,B,K,O),(13,LB,LG,K)]
p=Pic(BANDS,hires_rows=(0,1)); L=Level(p,11,'snow'); r=p.rect; q=random.Random(11)
L.kind=2; L.split=153
D0,D1,DM=14,30,22                                   # the drift: columns, and where the high part begins
T0,T1=17,23                                         # rows of the tunnel
# ---- falling snow: two pairs of chars that roll down, thin pixels
def flake(*xy):
    b=bytearray(16)
    for x,y,w in xy: b[y]|=((1<<w)-1)<<(8-w-x)
    return bytes(b)
F1=flake((1,2,2),(1,3,2),(6,11,1)); F2=flake((4,5,1),(2,13,1))
def flakes(cells):
    for c,row in cells:
        z=(F1,F2,F2)[(c*7+row//2*3)%3]; h=z[:8] if (row+c)%2 else z[8:]
        for y in range(8):
            for x in range(8):
                if h[y]>>(7-x)&1: p.p[row*8+y][c*8+x]=W
# ---- the house: tiled roof, skylights, chimney, brick wall, window
r(56,16,14,14,K); r(58,17,10,12,O); r(56,16,14,3,W)
for y in range(24,56):
    e=88+(y-24)//2//2*2
    r(0,y,e,1,K)
    if y%4==0:
        for x in range((y//4%2)*4,e-4,8): r(x,y,4,1,O)
    r(e-4,y,4,1,K)
r(0,24,88,1,K)
for x in (16,40): r(x,32,20,14,K); r(x+2,33,16,12,Y); r(x+8,33,2,12,K)
r(0,56,96,8,K); r(0,56,104,5,W); 
for x in range(4,104,12): r(x,61,4,1+(x//4)%3,W)
r(0,64,80,24,O)
for row in range(8):
    y=64+row*3; r(0,y+2,80,1,K)
    for x in range((row%2)*8,80,16): r(x,y,2,2,K)
r(24,64,32,24,K); r(26,67,28,18,Y); r(38,67,4,18,K); r(26,75,28,2,K)
# the veranda: snow on the roof (one can stand there), light behind the glass
r(0,88,80,16,K); r(0,88,80,6,W)
for x in range(2,80,16): r(x,94,4,2,W); r(x+8,94,2,1,W)
for x in range(4,78,16): r(x,98,10,5,Y)
L.stand(11,0,10)
r(0,104,80,80,Y); r(0,104,80,1,K)
for x in (0,38,78): r(x,104,2,80,K)
for x in (18,58): r(x,104,2,80,K)
r(0,120,80,1,K); r(0,136,80,48,LG); r(0,136,80,1,K)
for x in range(6,78,8): r(x,138,2,46,LB)
r(78,104,2,80,K)
for x,y in ((24,124),(64,130)): r(x,y,2,4,K); r(x-2,y+4,6,5,K)                     # plants inside
# ---- the hot tub with its lid on, snow on top
r(6,136,54,48,K); r(8,146,50,37,LG); 
for x in range(16,58,8): r(x,146,1*2,37,K)
r(8,142,50,3,K); r(8,136,50,6,W); r(4,137,2,4,W); r(60,137,2,4,W); r(10,142,6,2,W); r(34,142,10,2,W)
L.stand(17,1,7)
# ---- garden: picket fence far behind, trees, moon
def spruce(x,top,bot):                             # tiers of 16 lines, dark edge and dark under every tier
    for y in range(top,bot):
        n=(y-top)%16; a=((y-top)//16*4+2+n*3//4)//2*2
        r(x-a-2,y,2*a+6,1,K); r(x-a,y,2*a+2,1,G)
        for i in range(x-a,x+a+2,2):
            if n>=13 or (n>=9 and (i//2+y)%2==0) or (i//2*3+y*5)%16==0: r(i,y,2,1,K)
def disc(cx,cy,ry,k):
    for y in range(cy-ry,cy+ry):
        for x in range(cx-ry-2,cx+ry+2,2):
            if ((x+1-cx)**2+(y+.5-cy)**2)**.5<ry: r(x,y,2,1,k)
disc(140,34,9,Y)
for x,t in ((258,56),(280,40),(312,40),(296,24)): spruce(x,t,104)
for x in range(80,320,8): 
    r(x+2,124,4,28,K); r(x+2,122,4,2,W)
r(80,130,240,3,K); r(80,144,240,3,K)
for x in range(80,320,2):
    h=int(2*math.sin(x/19)+2*math.sin(x/7+1)); h=0; r(x,152,2,32,LB); r(x,152,2,1,W)
def dust(c0,c1,r0,r1,ks,share):                     # a few loose cells used over and over
    t=[[(q.randrange(3)*2,q.randrange(1,8),q.choice((2,4)),q.choice(ks)) for _ in range(2)] for _ in range(6)]
    for row in range(r0,r1):
        for c in range(c0,c1):
            if q.random()<share:
                for x,y,w,k in q.choice(t): r(c*8+x,row*8+y,w,1,k)
dust(10,40,20,23,(LG,),.4)
# ---- woodpile and shed
r(264,144,16,40,K); r(264,144,16,5,W)
for j,y in enumerate((150,158,166,174)):
    for x in (264,272): r(x,y,6,7,LG); r(x+2,y+2,2,3,K)
L.stand(18,33,35)
r(280,112,40,72,R); r(278,104,42,8,W); r(280,112,40,1,K); r(278,112,2,2,W)
for x in range(286,320,8): r(x,113,2,71,K)
r(280,113,2,71,K)
r(288,120,16,16,K); r(290,122,12,12,Y); r(296,122,2,12,K)
L.stand(13,35,40)
# cellar door: four chars, shut and open
SHUT=["KKKKKKKK","KRRRRRRK","KRKRRKRK","KRKRRKRK","KRKRRKRK","KRKRRKRK","KRKRRKRK","KRKRRKRK","KRKRRKRK","KRRRRRRK","KKKKKKKK","KRKRRKRK","KRKRRKRK","KRKRRKRK","KRKRRKRK","KRRRRRRK"]
OPEN=["RRRRRRRR","RKKKKKKR","RKKKKKKR","RKKKKKKR","RKKKKKKR","RKKKKKKR","RKKKKKKR","RKKKKKKR","RKKKKKKR","RKKKKKKR","RKKKKKKR","RKKKKKKR","RKKKKKKR","RKKKKKKR","RKKKKKKR","RKKKKKKR"]
code={'K':2,'R':3}
enc=lambda t: bytes(sum(code[ch]<<(6-2*i) for i,ch in enumerate(z)) for z in t)
four=lambda t:[enc([z[a:a+4] for z in t[b:b+8]]) for b in(0,8) for a in(0,4)]
for row in (21,22):
    for y in range(8):
        for x in range(8): r(296+x*2,row*8+y,2,1,{'K':K,'R':R}[SHUT[(row-21)*8+y][x]])
r(294,166,20,2,K)
L.exit=(152,178)
# ---- the drift
def top(x):
    c=x/8
    if c<DM: return 104+(1.5+1.5*math.sin(x/11) if x>D0*8+6 else (D0*8+6-x)*1.5)
    return max(40,40+(1.5+1.5*math.sin(x/13))+(max(0,DM*8+10-x))*2.6+max(0,x-(D1*8-12))*2.2)
for x in range(D0*8,D1*8,2):
    t=int(top(x)); r(x,t,2,184-t,W)
for x in range(D0*8,D1*8,2):                        # shadow on the side away from the moon, and wind ripples
    t=int(top(x))
    for y in range(t+3,184):
        k=B if y<104 else LB
        e=(D1*8-x)/26
        if e<.95 and (x//2+y)%2==0 and (e<.4 or (y+x//2)%4==0): r(x,y,2,1,k)
RIP=[[(0,2,14),(14,3,6)],[(2,5,18),(20,6,4)],[(4,1,8),(12,2,10)]]      # three ripples, on whole cells
for row in range(6,23):
    for c in range((DM if row<14 else D0)+1+row%2,D1-6,4):
        if q.random()<.62:
            for x,y,w in q.choice(RIP): r(c*8+x,row*8+y,w,1,B if row<13 else LB)
# snow that has been thrown away leaves a blue tunnel behind: one char for each row
for row in range(T0,T1):
    t=[[LB]*4 for _ in range(8)]
    if row==T0: t[0]=[LG]*4; t[1]=[LG,LB,LG,LB]; t[3]=[LB,LG,LB,LB]
    elif row==T1-1: t[7]=[LG]*4; t[6]=[LB,LG,LG,LB]; t[4]=[LG,LB,LB,LB]
    else: t[(row*3)%8][row%4]=LG; t[(row*5+2)%8][(row*3+1)%4]=LG
    L.behind.append(t)
for row in range(14,23): L.stand(row,D0,D1,3)
for row in range(5,14): L.stand(row,DM,D1,3)
L.stand(13,D0,DM,1); L.stand(5,DM,D1,1)
# ---- ground
r(0,184,320,16,W)
dust(0,40,23,25,(LG,LB),.8)
for x in range(20,120,12): r(x,188+(x//12)%2*3,4,2,LB)                      # paw prints
L.stand(23,0,40,2)
# ---- snow in the air, where the picture is empty
L.ring=[F1[:8],F1[8:],F2[:8],F2[8:],b'\1\2\3\4\5\6\7\10']+four(SHUT)+four(OPEN)
flakes([(c,row) for row in range(2,15) for c in range(40) if all(v==p.regs(row)[0] for y in range(8) for v in p.p[row*8+y][c*8:c*8+8])])
L.bone(7,9); L.bone(17,11); L.bone(32,16); r(288,88,24,8,K); L.ball(36,11)
L.mouse(286,23,116,290); L.mouse(166,13,112,166)
L.write(BANDS[1][1:],BANDS[2][1:],(20,17))
