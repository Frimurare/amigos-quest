"""The basement, group 6: 15 the laundry room, the bonus room in its washing machine, 16 the sauna. See src/cellar.asm and tools/cellspr.py."""
import math,sys
from c64pic import Pic
from level import *
from yard import nomice,thing,put,GEMA,fit
LB=14
want=lambda n: len(sys.argv)<2 or n in sys.argv
def code(p,row,rows):                               # rows of 4 letters -> char
    b,m1,m2=p.regs(row); N={'K':K,'W':W,'L':LG,'B':B,'R':R,'O':O,'b':BR,'Y':Y,'M':MG,'D':DG,'.':b}
    m={b:0,m1:1,m2:2}
    return bytes(sum(m.get(N[c],3)<<(6-2*i) for i,c in enumerate(z)) for z in rows)
def disc(n,inside,rim='K',lip='W',R0=15.2,R1=13.2):   # a round window of n x n cells, one letter = two pixels
    o=[]
    for y in range(n*8):
        z=''
        for x in range(n*4):
            dx=(x*2+1-n*4); dy=(y+.5-n*4); d=(dx*dx+dy*dy)**.5
            z+='.' if d>R0 else rim if d>R0-1.6 else lip if d>R1 else rim if d>R1-1.5 else inside(dx,dy,d)
        o.append(z)
    return o
def cells(p,row,pic,n):
    pic=[z.replace('.','W') for z in pic]
    return [code(p,row,[z[c*4:c*4+4] for z in pic[r*8:r*8+8]]) for r in range(n) for c in range(n)]
def suds(f):                                        # water below, clothes going round
    def g(dx,dy,d):
        a=math.atan2(dy,dx)+f*math.pi/3
        if d>5 and math.sin(a*3)>.45: return 'W' if math.sin(a)>-.2 else 'L'
        return 'B' if dy>-3+2*math.sin(dx/2.5+f*2) else 'K' if d<3 else 'L'
    return g
def laundry():
    BANDS=[(0,K,DG,O),(2,LG,K,W),(23,B,K,LB)]
    p=Pic(BANDS,hires_rows=(0,1)); L=Level(p,15,'laundry'); r=p.rect; L.kind=8
    OPEN=lambda dx,dy,d:'K' if d<9 else 'L' if (int(dx)+int(dy))%4<2 else 'K'
    L.ring=[c for f in (OPEN,suds(0),suds(1)) for c in cells(p,17,disc(4,f),4)]+[bytes([0x10]*8)]        # 48 = the thread of the spider
    # ceiling, and the thick pipes under it
    r(0,16,320,4,W); r(0,20,320,1,K)
    def pipe(x0,x1,y):
        r(x0,y,x1-x0,16,LG); r(x0,y,x1-x0,1,K); r(x0,y+1,x1-x0,5,W); r(x0,y+13,x1-x0,2,W); r(x0,y+15,x1-x0,1,K)
        for x in range(x0,x1,4): r(x+(0),y+11,2,1,K)
    pipe(112,320,48); L.stand(6,14,40)
    for x in (136,216,288): r(x,46,8,20,K); r(x+2,47,4,18,W); r(x+2,21,2,26,K)          # clamps
    r(104,46,12,20,K); r(106,47,8,18,W); r(108,49,2,14,LG)                              # the end of the pipe
    # the pillar, with the hatch where the mice live
    for x,c in ((152,K),(198,K)): r(x,64,2,120,c)
    r(154,64,4,120,W); r(192,64,6,120,W)
    r(162,164,28,20,K); r(164,165,24,19,W); r(166,167,20,17,K)
    for x,y in ((164,166),(186,166)): r(x,y,2,1,K)
    # tower: dryer on top of the washing machine
    def machine(y,win):
        r(16,y,64,64,K); r(18,y+1,60,62,W); r(18,y+12,60,1,K); r(18,y+60,60,1,K)
        r(20,y+3,18,7,K); r(22,y+4,14,5,LG); r(64,y+3,8,7,K); r(66,y+4,4,5,W); r(66,y+4,2,2,K)    # drawer, knob
        r(42,y+3,12,7,K); r(44,y+5,8,3,LG)
        r(74,y+14,2,44,LG)
        p.art(32,y+16,disc(4,win),{'K':K,'W':LG if win is DRY else W,'L':LG,'B':B,'.':W})
    DRY=lambda dx,dy,d:'L' if (dx*.7+dy)%9<3 else 'W'
    machine(64,DRY); machine(120,OPEN)
    r(16,120,64,1,K); r(24,183,8,1,K); r(64,183,8,1,K)
    L.stand(8,2,10)
    r(56,123,4,4,G)                                                                     # lamp: green = open
    # washbasin on its white cabinet, tap and mirror
    r(240,136,72,16,K); r(242,137,68,13,W); r(248,139,56,3,LG); r(248,139,56,1,K); r(242,148,68,2,LG)
    r(248,152,56,28,K); r(250,152,52,12,W); r(250,165,52,14,W); r(270,156,12,1,K); r(270,169,12,1,K); r(250,161,52,2,LG); r(250,177,52,2,LG)
    for x in (248,300): r(x,180,4,4,K)
    r(272,126,4,10,K); r(264,126,10,2,K); r(264,128,2,3,K); r(280,132,6,4,K)
    L.stand(17,30,39)
    r(248,72,56,40,K); r(250,73,52,38,LB if False else LG); r(250,73,52,1,W); r(250,73,2,38,W)
    for k in range(5): r(262+k*4,100-k*4,4,4,W); r(280+k*4,104-k*4,4,4,W)
    # shelf with bottles
    r(208,96,32,3,K); r(208,97,32,1,W); r(210,99,2,5,K); r(236,99,2,5,K); L.stand(12,26,30)
    r(210,84,8,12,K); r(212,86,4,9,B); r(212,82,4,3,K); r(222,86,6,10,K); r(224,88,2,7,R)
    # clothes line between pillar and tower: a stepping stone on the way
    r(88,104,56,3,K); r(88,105,56,1,W); L.stand(13,11,18)
    for x,c,h in ((96,R,18),(112,B,14),(128,R,16)): r(x,107,8,h,c); r(x-2 if x!=112 else x,107+h-4,10,4,c) if False else r(x+4,107+h-4,8,4,c); r(x,107,2,2,K)
    # floor: blue tiles with light joints, the drain
    r(0,184,320,1,K); r(0,185,320,1,LB)
    for x in range(0,320,40): r(x,186,2,14,LB)
    r(0,193,320,1,LB); r(204,186,32,6,K); 
    for x in range(208,234,4): r(x,188,2,2,LB)
    L.stand(23,0,40,2)
    fit(p,(R,B,G,Y))
    L.bone(14,4); L.bone(36,4); L.bone(27,9); L.bone(12,11); L.bone(36,21); put(L,"sausage",5,6,LG)
    nomice(L); L.write(BANDS[1][1:],BANDS[2][1:],(110,23))

def drum():
    BANDS=[(0,K,DG,O),(2,MG,K,W)]
    p=Pic(BANDS,hires_rows=(0,1)); L=Level(p,15,'drum'); L.file='l15b'; r=p.rect; L.kind=10; L.extra=dict(things=[],thin=[])
    CX,CY,RR=160,104,82
    for row in range(2,25):
        for c in range(40):
            dx=c*8+4-CX; dy=row*8+4-CY; d=(dx*dx+dy*dy)**.5
            if d<RR and row<23: continue
            r(c*8,row*8,8,8,K); L.attr[row*40+c]=3
            if d<RR+13 and row<24:                       # the wall of the drum, holes in steel
                r(c*8,row*8,8,8,W); r(c*8+2,row*8+2,4,4,K); 
            elif d<RR+20: r(c*8,row*8,8,8,K); r(c*8+((c+row)%2)*4,row*8+3,2,2,MG)
    for row in range(3,8):
        for c in range(4,7): r(c*8,row*8,8,7,R); r(c*8,row*8+7,8,1,K)
    ring=[]
    for k in range(20):
        a=2*math.pi*k/20; ring.append((round((CX-46*math.sin(a))/8-1),round((CY-4+46*math.cos(a))/8-.5)))
    open('../build/drum.inc','w').write('g_c     !byte '+','.join(str(a) for a,b in ring)+'\ng_r     !byte '+','.join(str(b) for a,b in ring)+'\n')
    for k in range(0,20,2): thing(L,*ring[k],[z.replace('K','.') for z in GEMA],{'c':R if k%4 else B,'W':W},MG)
    for c,row in ((17,11),(21,11),(17,14),(21,14)): thing(L,c,row,[z.replace('K','.') for z in GEMA],{'c':B,'W':W},MG)
    nomice(L); L.write(BANDS[1][1:],BANDS[1][1:],(148,19))

def sauna():
    BANDS=[(0,K,DG,O),(2,O,K,BR),(23,R,K,BR)]
    p=Pic(BANDS,hires_rows=(0,1)); L=Level(p,16,'sauna'); r=p.rect; L.kind=9
    w=[int(z.replace('.','0').replace('x','1'),2) for z in '....x... ...xx... ..xxx... ..xx.... ..xxx... ...xxx.. ....xxx. .....xx. .....xx. ....xx.. ...xx... ...x.... ........ .x....x. ........ .x......'.split()]     # a wisp of sixteen lines, rolls upwards
    L.ring=[bytes(w[:8]),bytes(w[8:])]          # steam
    # panelling: boards of 16 pixels with a groove, some knots
    for x in range(0,320,16): r(x,16,2,168,BR); 
    for x in range(0,320,32): r(x,16,2,168,K)
    for i in range(46):
        x=(i*56+i//5*24)%320//16*16+6; y=24+(i*37)%150; r(x,y,4,2,BR); r(x+2,y+2,2,1,BR)
    r(0,16,320,6,BR); r(0,22,320,1,K); r(0,176,320,8,BR); r(0,176,320,1,K)
    # benches: light slats, dark underneath
    def bench(c0,c1,row,foot):
        y=row*8; r(c0*8,y,(c1-c0)*8,5,Y); r(c0*8,y+5,(c1-c0)*8,1,K); r(c0*8,y+6,(c1-c0)*8,2,BR)
        for c in range(c0,c1): r(c*8+6,y+1,2,4,BR) if (c-c0)%3==2 else None
        r(c1*8-2,y,2,8,K)
        L.stand(row,c0,c1)
        for x in (c1*8-16,): r(x,y+8,8,foot*8-y-8,BR); r(x,y+8,2,foot*8-y-8,K); r(x+8,y+8,2,foot*8-y-8,K)
    bench(12,19,19,23); bench(0,13,15,23); bench(0,7,10,15)
    # the big dial
    def dial(cx,cy):
        for y in range(cy-20,cy+20):
            for x in range(cx-20,cx+20,2):
                d=((x+1-cx)**2+(y+.5-cy)**2)**.5
                if d<20: r(x,y,2,1,K if d>17.6 else W)
        for k in range(16):
            a=math.radians(-130+260*k/15); X=int(cx+14.2*math.sin(a))//2*2; Y0=int(cy-14.2*math.cos(a)); r(X,Y0,2,2,R if k>11 else K)
    dial(92,52)
    # stove with stones, and the low rail round it
    r(200,136,40,48,K); r(200,136,40,3,W); r(202,142,36,1,BR); r(216,150,8,2,W)
    for x,h in ((202,6),(208,9),(216,7),(222,10),(230,6)): r(x,136-h,8,h,K); r(x+2,136-h+1,4,2,W)
    L.stand(17,25,30)
    for a,b in ((168,200),(240,272)):
        r(a,144,b-a,4,Y); r(a,148,b-a,1,K); r(max(a,176),160,b-max(a,176),3,Y); r(max(a,176),163,b-max(a,176),1,K)
    for x in (176,256): r(x,144,8,40,Y); r(x+6,148,2,36,K); r(x,144,2,40,BR)
    L.stand(18,22,25); L.stand(18,30,34)
    # shelves near the ceiling, only the steam reaches them
    for c0,c1,row in ((18,24,7),(31,37,7)):
        y=row*8; r(c0*8,y,(c1-c0)*8,4,Y); r(c0*8,y+4,(c1-c0)*8,1,K); r(c0*8+4,y+5,4,6,K); r(c1*8-8,y+5,4,6,K); L.stand(row,c0,c1)
    # the lamp
    r(160,72,16,3,K); r(162,75,12,14,Y); r(160,75,2,14,K); r(174,75,2,14,K); r(160,89,16,1,K)
    # the rules
    r(248,80,64,32,W); 
    for t,x,y in (('SAUNA',260,83),('NO',272,92),('FARTING',252,101)):
        for i,ch in enumerate(t):
            g=font.G[ch].split()
            for yy in range(7):
                for xx in range(5):
                    if g[yy][xx]=='1': p.p[y+yy][x+i*8+xx]=O
    r(248,117,64,22,W)                              # how to get up to the shelves
    for t,x,y in (('WET DOG',252,120),('= STEAM',252,129)):
        for i,ch in enumerate(t):
            if ch==' ': continue
            g=font.G[ch].split()
            for yy in range(7):
                for xx in range(5):
                    if g[yy][xx]=='1': p.p[y+yy][x+i*8+xx]=O
    # the bucket: full of water, it shows in three windows, too
    r(152,164,24,20,K); r(154,165,20,18,BR); r(152,160,2,6,K); r(174,160,2,6,K); r(154,157,20,1,K); r(152,158,2,3,K); r(174,158,2,3,K)
    r(154,161,20,4,B); r(154,165,20,1,K); r(154,170,20,1,K); r(154,180,20,1,K)
    for c in (19,20,21): r(c*8+2,173,4,5,B)
    r(0,184,320,1,K)
    for x in range(20,320,64): r(x,190,24,1,BR); r(x+30,196,20,1,BR)
    L.stand(23,0,40,2)
    fit(p,(W,Y,B,R))
    L.bone(1,8); L.bone(3,13); L.bone(20,5); L.bone(33,5); L.bone(36,21); put(L,"sausage",15,17,O)
    nomice(L); L.write(BANDS[1][1:],BANDS[2][1:],(250,23))
if __name__=='__main__':
    for f in (laundry,drum,sauna):
        if want(f.__name__): f()
