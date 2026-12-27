"""The last level: the conservatory. Home at last. Glass walls, a long table, a stove that is lit, and Amigo's own bed."""
import random
from c64pic import Pic
from level import *
N=19
BANDS=[(0,K,DG,O),(2,LG,K,O),(23,O,K,BR)]
p=Pic(BANDS,hires_rows=(0,1)); L=Level(p,N,'conserv'); r=p.rect; q=random.Random(30)
# ---- outside: grey winter sky, bare trees, lawn, paving
def tree(x,top):                                    # dark firs in the haze, all on whole cells
    for y in range(top,90):
        n=(y-top)%12; w=((y-top)//12*3+1+n*2//3)//2*2
        r(x-w,y,2*w+2,1,K)
        if n in (3,7): r(x-w//4*2,y,2,1,LG)
for x,t in ((20,56),(44,44),(60,60),(84,48),(104,64),(188,52),(204,62)): tree(x,t)
r(0,88,224,24,G)
for c in range(0,28):                               # the hedge at the far end
    for y in range(8):
        for i in range(4):
            if (i*3+y*5+c)%7<(3 if y<6 else 1): r(c*8+i*2,88+y,2,1,K)
TUFT=[[(0,2),(4,5)],[(2,1),(6,6)],[(4,3)]]
for row in range(12,14):
    for c in range(28):
        if q.random()<.3:
            for x,y in q.choice(TUFT): r(c*8+x,row*8+y,2,2,K)
r(0,112,224,72,LG)                                  # paving
for row,o in ((14,0),(16,1),(18,0),(20,1),(22,0)):    # big flagstones, only a few dots of the joints
    for c in range(28):
        for i in range(0,8,4): r(c*8+i,row*8+7,2,1,K)
        if c%4==o*2: r(c*8,row*8,2,2,K); r(c*8,row*8+4,2,1,K)
# the hot tub with its lid on
r(152,88,56,40,O); r(152,86,56,2,K); r(148,80,64,8,K); r(152,82,56,1,O)
for x in range(158,208,8): r(x,88,2,40,K)
r(152,88,2,40,K); r(206,88,2,40,K); r(152,127,56,1,K)
# white garden table with two chairs, far away
r(16,120,40,3,W); r(16,123,40,1,K); r(34,124,4,16,W); r(26,140,20,2,W)
# ---- the frame: roof beam and posts, white
r(0,16,320,16,W); r(0,31,320,1,K); r(0,23,320,1,K)
for x in range(16,320,32): r(x,24,2,7,K)
for c in (0,9,18,27): r(c*8,32,8,152,W); r(c*8,32,2,152,K); r(c*8+6,32,2,152,K)
for a,b in ((1,9),(10,18),(19,27)): r(a*8,144,(b-a)*8,8,W); r(a*8,144,(b-a)*8,1,K); r(a*8,151,(b-a)*8,1,K)
# ---- the house: yellow brick, window with a sill
r(224,32,96,152,Y)
for row in range(4,23):
    for h in (0,4):
        y=row*8+h; r(224,y+3,96,1,O)
        for x in range(224+(4 if h else 0),320,8): r(x,y,2,3,O)
r(240,40,72,56,W); r(240,40,72,1,K); r(240,40,2,56,K); r(310,40,2,56,K)
for x,w in ((248,32),(288,16)):                      # curtains, lamplight behind them
    r(x,48,w,48,O); r(x,48,w,1,K); r(x,48,2,48,K); r(x+w-2,48,2,48,K)
    for i in range(6,w-4,6): r(x+i,50,2,46,K if i%12 else O)
r(232,96,88,8,W); r(232,96,88,1,K); r(232,103,88,1,K); r(232,96,2,8,K); L.stand(12,29,40)
# ---- ceiling lamp: black drum shade, a platform in the air
r(118,32,2,56,K); r(96,88,48,24,K); r(98,89,44,1,O); r(98,109,44,2,O); r(112,112,16,4,Y)
for x in range(102,140,8): r(x,94+(x//8%2)*4,4,3,O); 
L.stand(11,12,18)
# ---- the spider's thread
r(164,32,2,92,K)
# ---- the long table
r(80,136,112,8,O); r(80,136,112,1,K); r(80,143,112,1,K)
for x in range(88,190,16): r(x,137,2,6,K)
r(80,136,2,8,K); r(190,136,2,8,K); r(80,144,112,3,K)
for x in (88,176): r(x,144,8,40,O); r(x,144,2,40,K); r(x+6,144,2,40,K)
L.stand(17,10,24)
# ---- garden chair: black frame, dark blue cushions
def chair(x):
    r(x,120,16,40,K); r(x+2,122,12,36,B); r(x+2,132,12,1,K); r(x+2,144,12,1,K)
    r(x,160,40,8,K); r(x+2,161,36,5,B); r(x+18,161,2,5,K); r(x+16,144,22,2,K); r(x+34,146,2,14,K)
    for i in range(16): r(x+4+i//4*2,168+i,2,1,K); r(x+34-i//4*2,168+i,2,1,K)
chair(32); L.stand(20,4,9)
# ---- cast iron stove, lit
r(212,32,8,108,K); r(214,32,2,108,O)
r(200,140,32,40,K); r(196,136,40,5,K); r(198,137,36,1,O); r(200,180,6,4,K); r(226,180,6,4,K)
r(202,142,28,1,O); r(204,171,24,1,O); r(204,174,24,1,O)
import math
def fire(f):                                        # four pictures of 8 x 24 double pixels: black, orange, yellow
    g=[[K]*8 for _ in range(24)]
    for x in range(8):
        h=13+4*math.sin(x*1.9+f*1.57)+3*math.sin(x*3.1-f*3.14+1)+(2 if 2<=x<=5 else -1)
        for y in range(24):
            up=21-y
            if 0<=up<h: g[y][x]=O
            if 0<=up<h*.6-1+((x+f)%2): g[y][x]=Y
            if h+2<up<h+4 and (x*3+f*5)%7==0: g[y][x]=Y      # sparks
    for x in range(8):
        g[21][x]=O if (x+f)%4 else Y; g[22][x]=O if x%4 else K; g[23][x]=K
    for y in range(24): g[y][3]=K                    # the bar of the door
    if f==0: g[4][1]=g[2][6]=Y                       # yellow in every cell of the first picture: it decides the colour
    return g
FR=[fire(f) for f in range(4)]
assert all(any(Y in FR[0][y][b*4:b*4+4] for y in range(a*8,a*8+8)) for a in range(3) for b in range(2))
def fire_chars(g): return [bytes(sum({K:1,O:2,Y:3}[g[a*8+y][b*4+i]]<<(6-2*i) for i in range(4)) for y in range(8)) for a in range(3) for b in range(2)]
L.kind=3; L.ring=[c for g in FR for c in fire_chars(g)]
for y in range(24):
    for x in range(8): r(208+x*2,144+y,2,1,FR[0][y][x])
L.stand(17,25,29)
# ---- sideboard, teak
r(240,136,56,48,O); r(240,136,56,1,K); r(240,136,2,48,K); r(294,136,2,48,K); r(240,143,56,1,K); r(266,144,2,36,K); r(240,180,56,2,K)
for x in (262,270): r(x,158,2,6,K)
r(242,182,52,2,K); L.stand(17,30,37)
# ---- Amigo's own bed, grey and soft
r(280,164,40,20,K); r(280,164,8,2,O); r(296,164,16,4,O)
r(282,166,6,16,LG); r(312,166,6,16,LG); r(288,168,24,6,W); r(288,166,24,2,K); r(290,170,4,1,LG); r(302,171,6,1,LG)
r(284,174,32,8,LG); r(284,174,32,1,K); r(288,177,4,1,K); r(298,178,6,1,K); r(310,177,2,1,K); r(284,182,32,2,K)
# ---- floor boards
r(0,184,320,1,K); r(0,191,320,1,K)
for x in range(0,320,64): r(x,185,2,6,K); r(x+32,192,2,8,K)
L.stand(23,0,40,2)
L.bone(13,10); L.bone(32,10); L.bone(20,16); L.bone(11,21); L.ball(33,16)
L.mouse(100,17,84,150); L.mouse(200,23,60,250)
L.guest=6; L.mux=200; L.slots=[2,10,4,0]; L.guests=[(153,20,16,108,0)]
if __name__=='__main__': L.write(BANDS[1][1:],BANDS[2][1:],(10,23))
