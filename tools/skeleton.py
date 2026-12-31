"""The GAME OVER picture: a churchyard at night and a French bulldog skeleton that dances. 320 x 200 hires.
-> build/overpic.bin (colours, screen, bitmap packed), build/skel.bin (8 frames of 12 x 14 cells, packed together), build/over.png"""
import math,random,sys
from PIL import Image,ImageDraw
import font
from c64pic import PAL
from pack import pack
W,H,S=96,112,4
B='../build/'
def rot(p,a,o=(0,0)):
    c,s=math.cos(math.radians(a)),math.sin(math.radians(a)); return (o[0]+p[0]*c-p[1]*s,o[1]+p[0]*s+p[1]*c)
class Fr:
    def __init__(f): f.im=Image.new('L',(W*S,H*S),0); f.d=ImageDraw.Draw(f.im)
    def line(f,a,b,w,c=255): f.d.line([(a[0]*S,a[1]*S),(b[0]*S,b[1]*S)],fill=c,width=int(w*S))
    def dot(f,p,r,c=255,ry=None): ry=ry or r; f.d.ellipse([(p[0]-r)*S,(p[1]-ry)*S,(p[0]+r)*S,(p[1]+ry)*S],fill=c)
    def poly(f,pts,c=255): f.d.polygon([(x*S,y*S) for x,y in pts],fill=c)
    def bone(f,a,b,w=2.2,k=2.4):                      # a long bone: two knobs at each end, a black rim keeps it apart from what is behind
        L=math.hypot(b[0]-a[0],b[1]-a[1]) or 1; u=((b[0]-a[0])/L,(b[1]-a[1])/L); n=(-u[1],u[0])
        kn=[(p[0]+s*n[0]*1.6,p[1]+s*n[1]*1.6) for p in (a,b) for s in (-1,1)]
        f.line(a,b,w+2.4,0); [f.dot(p,k*.8+1.2,0) for p in kn]
        f.line(a,b,w); [f.dot(p,k*.8) for p in kn]
    def paw(f,p,a):                                   # toes
        f.dot(p,3.4,0); f.dot(p,2.4)
        for t in (-42,0,42):
            q=rot((0,5.2),a+t,p); f.line(p,q,2.6,0); f.line(p,q,1.5); f.dot(q,1.3)
    def out(f):
        g=f.im.resize((W,H),Image.BOX); return [[g.getpixel((x,y))>118 for x in range(W)] for y in range(H)]
def limb(f,o,a1,l1,a2,l2,pa):
    k=rot((0,l1),a1,o); e=rot((0,l2),a2,k); f.bone(o,k); f.bone(k,e,1.9,2.1); f.paw(e,pa)
def skull(f,c,t,jaw):
    P=lambda x,y: rot((x,y),t,c)
    def pl(pts,col=255): f.poly([P(x,y) for x,y in pts],col)
    for s in (-1,1):                                  # the bat ears: only an outline, there is no bone in them
        e=[(s*x,y) for x,y in ((6.5,-11),(9.5,-23),(14,-27.5),(18.5,-24.5),(20,-15),(18,-6))]
        pl([(s*x,y) for x,y in ((5,-10),(8,-24),(14,-29.5),(20,-25.5),(21.7,-15),(19.5,-4))],0); pl(e)
        pl([(s*x,y) for x,y in ((9,-12),(11.2,-21.5),(14,-24.6),(16.7,-22.5),(17.8,-15),(16,-8))],0)
    f.dot(P(0,-3),18.6,0,13.8)
    pl([(-19,-6),(-15,-12.5),(-8,-15),(0,-13.6),(8,-15),(15,-12.5),(19,-6),(19.5,1),(16.5,6),(12,8),(11,12),(5,13.5),(0,12.5),(-5,13.5),(-11,12),(-12,8),(-16.5,6),(-19.5,1)])
    for s in (-1,1):
        q=P(s*10.2,-2); f.dot(q,5.9,0,5.6); f.dot(P(s*9.2,-1),1.4)            # a spark far in
    pl([(0,2),(3.2,5.4),(1.2,7.6),(0,6.6),(-1.2,7.6),(-3.2,5.4)],0)
    pl([(-.7,-13),(.7,-13),(.5,-7),(-.5,-7)],0)
    J=lambda pts,col=255: pl([(x,y+jaw) for x,y in pts],col)                  # the underbite
    J([(-13.5,8),(-10,12.5),(10,12.5),(13.5,8),(13,16),(8.5,20.5),(0,21.5),(-8.5,20.5),(-13,16)],0)
    J([(-12,10),(-9.8,14.4),(9.8,14.4),(12,10),(11.6,15.4),(7.8,19.2),(0,20),(-7.8,19.2),(-11.6,15.4)])
    for x in (-8,8): J([(x-3,13.4),(x,5.8),(x+3,13.4)],0); J([(x-1.9,14.6),(x,7.6),(x+1.9,14.6)])               # the two big ones
    for x in range(-5,6,2): J([(x-.45,14.6),(x-.45,17),(x+.45,17),(x+.45,14.6)],0)
def frame(hx,tilt,lean,la,ra,ll,rl,jaw=0,dy=0):
    f=Fr(); hip=(48+hx,76+dy); neck=rot((0,-27),lean,hip)
    # tail stub, legs, pelvis
    limb(f,(hip[0]-6,hip[1]+3),ll[0],14,ll[1],13,ll[2]); limb(f,(hip[0]+6,hip[1]+3),rl[0],14,rl[1],13,rl[2])
    for s in (-1,1): f.poly([rot(p,lean*.4,hip) for p in ((0,-2),(s*9,-4),(s*10.5,1),(s*6,6),(s*2,4))])
    f.dot(rot((-4.4,.6),0,hip),1.7,0); f.dot(rot((4.4,.6),0,hip),1.7,0)
    for i in range(7):                                # spine
        p=rot((0,-4-i*3.7),lean*(.5+i/12),hip); f.dot(p,2.5,0,2.1); f.dot(p,1.9,255,1.4)
    for i,w in enumerate((8,11,12.5,12)):             # ribs
        c=rot((0,-11.5-i*4.1),lean,hip)
        for s in (-1,1):
            pts=[rot(q,lean,c) for q in ((s*1.5,0),(s*w*.6,-1.8),(s*w,.8),(s*w*.86,3.2))]
            for a,b in zip(pts,pts[1:]): f.line(a,b,1.6)
    sh=[rot((s*12.5,-1),lean,neck) for s in (-1,1)]
    f.line(sh[0],sh[1],2)
    limb(f,sh[0],la[0],13,la[1],12,la[2]); limb(f,sh[1],ra[0],13,ra[1],12,ra[2])
    skull(f,rot((0,-20),lean*.8+tilt*.3,neck),tilt,jaw); return f.out()
# angles: 0 = straight down, 90 = to the left, -90 = to the right, 180 = up
POSE=[
 dict(hx=0,tilt=0,lean=0,la=(75,155,170),ra=(-75,-155,-170),ll=(28,-14,60),rl=(-28,14,-60),jaw=1.5,dy=2),            # both arms up, knees out
 dict(hx=4,tilt=-11,lean=-7,la=(70,20,10),ra=(-105,-170,-180),ll=(62,8,50),rl=(-6,6,-60),jaw=0,dy=0),               # kicks
 dict(hx=2,tilt=9,lean=6,la=(95,165,175),ra=(-60,35,60),ll=(8,-4,60),rl=(-40,24,-60),jaw=2,dy=1),
 dict(hx=5,tilt=-6,lean=-10,la=(110,75,70),ra=(-115,-80,-75),ll=(35,35,70),rl=(-24,10,-60),jaw=0,dy=1),             # both arms out
]
mir=lambda g: [r[::-1] for r in g]
G=[frame(**p) for p in POSE]; FR=[z for g in G for z in (g,mir(g))]
def cells(g): return bytes(sum(g[r*8+y][c*8+x]<<(7-x) for x in range(8)) for r in range(H//8) for c in range(W//8) for y in range(8))
sk=b''.join(cells(g) for g in FR); ps=pack(sk); open(B+'skel.bin','wb').write(ps); print('skeleton',len(sk),'->',len(ps),'bytes')
# ---- the churchyard
K,W1,R,G5,B6,Y,OR,BR,LR,DG,GR,LG,LB,LGR=0,1,2,5,6,7,8,9,10,11,12,13,14,15
P=[[K]*320 for _ in range(200)]
def px(x,y,c):
    if 0<=x<320 and 0<=y<200: P[y][x]=c
def rect(x,y,w,h,c): [px(i,j,c) for j in range(y,y+h) for i in range(x,x+w)]
def text(x,y,s,c,bw=1,bh=1):
    for i,ch in enumerate(s):
        g=font.glyph(ch)
        for r in range(8):
            for q in range(8):
                if g[r]>>(7-q)&1: rect(x+(i*8+q)*bw,y+r*bh,bw,bh,c)
rnd=random.Random(5)
if 1:
    # GAME OVER: letters of 24 x 32, drops under them, a colour for each row
    text(52,2,'GAME',W1,3,4); text(172,2,'OVER',W1,3,4)
    # drips
    tops=[(x,max((y for y in range(0,36) if P[y][x]==W1),default=-1)) for x in range(320)]
    for x0,l in ((60,6),(79,10),(98,5),(124,9),(146,6),(178,8),(200,4),(207,11),(228,6),(252,9)):
        for x in range(x0,x0+3):
            if tops[x][1]>20: rect(x,tops[x][1]+1,1,l-(x!=x0+1),W1)
    for y in range(48):
        for x in range(320):
            if P[y][x]==W1: P[y][x]=(Y,OR,OR,LR,R,R)[y//8]
    # the moon, with a bite of cloud
    for y in range(-19,20):
        for x in range(-19,20):
            if x*x+y*y<=350: px(284+x,72+y,Y)
    for cx,cy,r in ((276,66,4),(290,76,5),(287,62,2),(277,81,2.5)):
        for y in range(-6,7):
            for x in range(-6,7):
                if r*r-r*1.6<x*x+y*y<=r*r: px(int(cx+x),int(cy+y),K)
    for x,y in ((20,58),(44,72),(70,54),(96,66),(238,56),(254,92),(308,104),(12,92),(88,90),(312,52),(232,82)): px(x,y,W1); px(x+1,y,W1)
    def bat(x,y):
        for j,r in enumerate(('..#.........#..','.###..#.#..###.','#####.###.#####','###############','##.###########.','#...#..#..#...#','.......#.......')):
            for i,ch in enumerate(r):
                if ch=='#': px(x+i,y+j,4)
    bat(26,60); bat(72,72); bat(242,64-8)
    # stones
    def stone(x,w,y,h,c):
        for j in range(h):
            for i in range(w):
                r=w/2; d=math.hypot(i-r+.5,j-r+.5)
                if j>=r or d<=r: px(x+i,y+j,c)
        for k in range(26): px(x+rnd.randrange(3,w-3),y+rnd.randrange(12,h),K)
    stone(24,64,96,72,GR); stone(240,56,104,64,GR); 
    text(44,110,'RIP',K); 
    def bone(x,y,c):
        for j,r in enumerate(('.##............##.','####..........####','.################.','..##############..','.################.','####..........####','.##............##.')):
            for i,ch in enumerate(r):
                if ch=='#': px(x+i,y+j,c)
    bone(47,124,K); text(40,136,'GOOD',K); text(44,145,'BOY',K)
    text(252,122,'HERE',K); text(252,131,'LIES',K); text(244,140,'A MOUSE'[:6].strip().center(6) if 0 else 'A CAT ',K)
    # a cross and a fence far away
    rect(104,128,4,40,BR); rect(96,136,20,4,BR)
    for x in range(208,232,8): rect(x+2,140,3,28,DG); px(x+3,139,DG); 
    rect(208,146,24,2,DG); rect(208,158,24,2,DG)
    # the ground
    for x in range(320):
        h=rnd.choice((0,1,2,2,3,4,5)); rect(x,165-h if not 112<=x<208 else 165,1,11+h,G5)
    rect(0,168,320,7,G5)
    for k in range(260): px(rnd.randrange(320),rnd.randrange(168,175),K)
def hires(P):
    bm=bytearray(8000); sc=bytearray(1000); lost=0
    for r in range(25):
        for c in range(40):
            q=[P[r*8+y][c*8+x] for y in range(8) for x in range(8)]; u=sorted(set(q),key=lambda k:-q.count(k))
            if len(u)>2: lost+=1; u=[K]+[v for v in u if v!=K][:1] if K in u else u[:2]; q=[v if v in u else u[1] for v in q]
            f=next((v for v in u if v!=K),K); b=next((v for v in u if v!=f),K); sc[r*40+c]=f<<4|b
            for y in range(8): bm[(r*40+c)*8+y]=sum((q[y*8+x]==f and f!=b)<<(7-x) for x in range(8))
    return bm,sc,lost
bm,sc,lost=hires(P)
C0,R0=14,6
for r in range(14):
    for c in range(12): sc[(R0+r)*40+C0+c]=0x10; bm[((R0+r)*40+C0+c)*8:((R0+r)*40+C0+c)*8+8]=bytes(8)
for x in range(C0,C0+12):                                 # the ground where he dances, one row lower
    pass
for r in (22,23,24): sc[r*40:r*40+40]=bytes([{22:0x10,23:0x70,24:0xf0}[r]])*40
d=bytes(1024)+bytes(sc)+bytes(24)+bytes(bm); p=pack(d); open(B+'overpic.bin','wb').write(p); print('churchyard',len(p),'bytes, cells with too many colours',lost)
if __name__=='__main__':
    im=Image.new('RGB',(320,200)); q=im.load()
    for r in range(25):
        for c in range(40):
            for y in range(8):
                for x in range(8): q[c*8+x,r*8+y]=PAL[sc[r*40+c]>>4 if bm[(r*40+c)*8+y]>>(7-x)&1 else sc[r*40+c]&15]
    for y in range(H):
        for x in range(W): q[C0*8+x,R0*8+y]=PAL[1 if FR[2][y][x] else 0]
    im.resize((960,600),0).save(B+'over.png')
