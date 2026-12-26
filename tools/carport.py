"""Level 2, The Carport: Ulf's blue-green 1925 Model T runabout, woodpile and apple crates."""
import math
from c64pic import Pic
from level import *
BANDS=[(0,K,DG,O),(2,LG,DG,O),(23,MG,DG,LG)]
p=Pic(BANDS,hires_rows=(0,1)); L=Level(p,2,'carport')
r=p.rect
def disc(cx,cy,ry,c,y0=0,y1=199,ri=0):         # round on screen: hires radius = ry, drawn in 2 pixel steps
    for y in range(cy-ry,cy+ry):
        if not y0<=y<=y1: continue
        for x in range((cx-ry-2)//2*2,cx+ry+2,2):
            d=math.hypot(x+1-cx,y+.5-cy)
            if ri<=d<ry: r(x,y,2,1,c)
def line(x0,y0,x1,y1,c,w=2):
    n=max(abs(x1-x0)//2,abs(y1-y0),1)
    for i in range(n+1): r(int(round((x0+(x1-x0)*i/n)/2))*2,round(y0+(y1-y0)*i/n),w,1,c)
# plank wall
for x in range(22,304,16):
    for y in range(24,184): 
        if y%4: r(x,y,2,1,DG)
# roof beam and posts
r(0,16,320,8,O); r(0,16,320,1,Y); r(0,23,320,1,DG)
for x in range(40,320,64): r(x,18,2,1,DG); r(x+20,20,14,1,DG)
for x in (0,304):
    r(x,24,16,160,O); r(x,24,2,160,Y); r(x+14,24,2,160,DG)
    for y in range(34,180,18): r(x+6,y,2,7,DG)
for i in range(22):                              # braces
    r(16+i*2,45-i,2,1,O) if False else None
    r(16,24+i,(22-i)*2,1,O); r(16+(22-i)*2-2,24+i,2,1,DG)
    r(304-(22-i)*2,24+i,(22-i)*2,1,O); r(304-(22-i)*2,24+i,2,1,DG)
# strip light
r(128,24,2,8,DG); r(190,24,2,8,DG); r(112,32,96,8,Y); r(112,32,96,1,DG); r(112,39,96,1,DG); r(112,32,4,8,DG); r(204,32,4,8,DG)
# shelves
def shelf(c0,c1):
    x,w=c0*8,(c1-c0)*8
    r(x,96,w,1,DG); r(x,97,w,2,Y); r(x,99,w,4,O); r(x,103,w,1,DG)
shelf(2,10); shelf(31,38)
for x in (40,280): r(x,104,8,8,O); r(x,104,2,8,DG); r(x+6,104,2,8,DG); r(x,111,8,1,DG)
# woodpile, cols 2-9: ends of round logs
def log(x,y):
    disc(x+8,y+8,8,DG); disc(x+8,y+8,7,Y); disc(x+8,y+8,5,O); disc(x+8,y+8,2,DG)
for j in range(3):
    for i in range(4): log(16+i*16,136+j*16)
# apple crates, cols 32-37
for y in (136,160):
    r(256,y+2,48,6,DG)
    for i in range(6):
        x=256+i*8; r(x+2,y+1,4,1,R); r(x,y+2,6,5,R); r(x+2,y,2,1,DG)
    r(256,y+8,48,16,O); r(256,y+8,48,1,Y); r(256,y+15,48,1,DG); r(256,y+16,48,1,Y); r(256,y+23,48,1,DG)
    for x in (256,302): r(x,y+8,2,16,DG)
    for x in (262,296): r(x,y+11,2,1,DG); r(x,y+19,2,1,DG)
# ------------------------------------------------ the Model T, nose to the right
T=C                                              # body: cyan darkened with dark grey = petrol
def body(x,y,w,h):
    for j in range(h):
        for i in range(0,w,2): r(x+i,y+j,2,1,DG if ((x+i)//2+(y+j))%2 and j>h//3 else T)
# folding top
r(112,96,80,1,DG); r(110,97,86,5,K); r(108,98,2,5,K); r(110,102,86,1,DG); r(116,98,70,1,DG)
r(108,103,22,24,K); r(110,104,2,22,DG); r(120,104,2,22,DG)
# windscreen and steering wheel
r(190,103,2,33,DG); r(192,103,2,33,K)
line(174,118,184,128,K); line(180,123,188,134,K)
# seat
r(130,118,8,18,K); r(138,126,22,10,K); r(132,119,4,15,O) if False else None
# pickup box, tub, bonnet
body(82,138,46,20); r(80,136,50,2,DG); r(80,136,2,24,DG); r(82,157,46,1,DG)
for x in (92,104,116): r(x,140,2,16,DG)
body(130,136,64,24); r(128,136,66,1,DG); r(128,136,2,24,DG); r(192,136,2,24,DG); r(162,138,2,22,DG); r(166,144,6,1,DG)
body(194,138,38,22); r(194,136,38,2,DG); r(194,159,38,1,DG)
for x in range(204,226,4): r(x,144,2,11,DG)
# radiator (no maker's badge) and head lamp
r(232,134,8,26,K); r(234,132,4,2,K); r(234,137,4,20,DG)
for y in range(138,156,2): r(234,y,4,1,K)
r(240,143,4,2,DG); disc(248,144,7,DG); disc(248,144,5,Y)
# chassis, running board, crank
r(96,160,144,3,K); r(120,170,92,3,K); r(120,173,92,1,DG); r(140,163,2,7,K); r(190,163,2,7,K)
r(242,166,10,1,K); r(250,166,2,7,K); r(250,172,6,1,K)
# wheels and mudguards
for cx in (100,228):
    disc(cx,168,24,DG,y1=161,ri=20)
    disc(cx,168,16,K,ri=13); 
    for a in range(0,360,30):
        c,s_=math.cos(math.radians(a)),math.sin(math.radians(a)); line(int(cx+c*4)-1,int(168+s_*4),int(cx+c*12)-1,int(168+s_*12),O)
    disc(cx,168,4,O); disc(cx,168,2,DG)
for c in (10,11,12,13,14,26,27,28):              # black tyres and blue-green paint do not fit in one cell: dark under the mudguard
    for y in range(152,160):
        for x in range(c*8,c*8+8):
            if p.p[y][x]==C: p.p[y][x]=DG
# gravel floor
import random; q=random.Random(1925)
r(0,184,320,1,DG)
tiles=[[(q.randrange(4)*2,q.randrange(1,8),q.choice((DG,LG,LG))) for _ in range(q.choice((1,2,3,4)))] for _ in range(9)]
for c in range(40):
    for row in (23,24):
        for x,y,k in q.choice(tiles): r(c*8+x,row*8+y,2,1,k)
L.bone(4,10,DG); L.bone(34,10,DG); L.bone(18,10,DG); L.ball(26,16,DG)
L.stand(12,2,10); L.stand(12,31,38); L.stand(17,2,10); L.stand(17,32,38); L.stand(12,14,25); L.stand(17,25,31); L.stand(23,0,40,2)
L.mouse(150,12,112,176); L.mouse(230,23,110,280)
L.write(BANDS[1][1:],BANDS[2][1:],(20,23))
