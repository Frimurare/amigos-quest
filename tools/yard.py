"""The backyard by night, group 5: 12 the deer, 13 the apple tree, 14 the roof, and the bonus room in the chimney."""
import random,math,sys
from c64pic import Pic
from level import *
from sprites import *
SKY=B
APPLE=["KKKKRKKK","KKRRKRRK","KRRRRRRR","KRKRRRRR","KRKRRRRR","KRRRRRRR","KKRRRRRK","KKKRKRKK"]
SAUSAGE=['............','.RR......RR.','.RRRRRRRRRR.','..RKRRKRRR..','...RRRRRR...','............']
BIG=[bytes(z) for z in ([0,0,0,0x10,0x38,0x10,0,0],[0,0,8,0x1c,8,0,0,0],[0,0,0x20,0x70,0x20,0,0,0])]     # they twinkle, src/yard.asm
def stars(p,r,q,cells,n):                           # single pixels, three kinds of cells
    KIND=[[(2,3)],[(4,1),(0,6)],[(6,5)]]
    for i,(c,row) in enumerate(q.sample(cells,min(n,len(cells)))):
        if i<12:
            for y in range(8):
                for x in range(8):
                    if BIG[i%3][y]>>(7-x)&1: p.p[row*8+y][c*8+x]=W
            continue
        for x,y in q.choice(KIND): p.p[row*8+y][c*8+x]=W
def free(p,rows,cols=range(40)): return [(c,row) for row in rows for c in cols if all(v==p.regs(row)[0] for y in range(8) for v in p.p[row*8+y][c*8:c*8+8])]
def moon(p,cx,cy,ry):
    for y in range(cy-ry,cy+ry):
        for x in range(cx-ry-2,cx+ry+2,2):
            d=((x+1-cx)**2+(y+.5-cy)**2)**.5
            if d<ry: p.rect(x,y,2,1,Y)
    for x,y in ((-4,-3),(2,2),(-2,4),(4,-4)): p.rect(cx+x,cy+y,2,1,BR)
T_IN=["GGGGGGGG","GGKKGGGG","GKGGKGGG","GGGGGGGK","KGGGGGKG","GGGKGGGG","GGKGKGGG","GGGGGGGG"]      # leaves, 8 double pixels wide = two cells
T_IN=[z for z in T_IN]
def edge_tile(dx,dy,v):                             # leaves that thin out towards (dx,dy)
    o=[]
    for y in range(8):
        z=''
        for x in range(4):
            d=(dx*(x*2-3)+dy*(y-3.5))+((x*5+y*3+v*2)%5-2)*.9
            z+='.' if d>1.5 else 'K' if d>.2 or (x*3+y*5+v)%6==0 else 'G'
        o.append(z)
    return o
def crown(p,cells,sky=True):                        # cells of leaves; the outline gets thin edges
    S=set(cells)
    for c,row in S:
        dx=((c+1,row) not in S)-((c-1,row) not in S); dy=((c,row+1) not in S)-((c,row-1) not in S)
        t=[z[(c%2)*4:(c%2)*4+4] for z in T_IN[(row%2)*4:]+T_IN[:(row%2)*4]] if (dx,dy)==(0,0) else edge_tile(dx,dy,0)
        p.art(c*8,row*8,t,{'G':G,'K':K})
def oval(cx,cy,rx,ry): return [(c,r) for r in range(2,23) for c in range(40) if ((c+.5-cx)/rx)**2+((r+.5-cy)/ry)**2<1]
def fit(p,keep=(R,Y,W,G)):                          # cells with too many colours: the most important one stays, the rest goes dark
    for row in range(1,25):
        b=p.regs(row)
        for c in range(40):
            if p.cell(c,row): continue
            px=[p.p[row*8+y][c*8:c*8+8] for y in range(8)]; used={v for z in px for v in z}-set(b); k=[f for f in keep if f in used]; k=k[0] if k else None
            for y in range(8):
                for i in range(0,8,2):
                    v=px[y][i] if px[y][i] in b else px[y][i+1]
                    if v not in b and v!=k: v=K if v!=O else BR if BR in b else K
                    if v not in b and v!=k: v=b[0]
                    p.p[row*8+y][c*8+i]=p.p[row*8+y][c*8+i+1]=v
def put(L,what,col,row,bg):                         # bone, ball or apple on a plain ground, so that the colours fit
    L.keep(col,row); w=L.wall.pop(); L.p.rect(col*8,row*8,16 if what=='apple' else 24,8,bg)
    if what=='bone': L.bone(col,row)
    elif what=='ball': L.ball(col,row)
    elif what=='apple': L.keep(col,row); L.p.art(col*8,row*8,APPLE,{'K':K,'R':R}); L.items.append((col,row,1,8))
    else: L.keep(col,row); L.p.art(col*8,row*8+1,SAUSAGE,{'K':K,'R':R}); L.items.append((col,row,1,12))
    L.wall[-1]=w
def grass(p,q,c0=0,c1=40):
    r=p.rect; r(c0*8,184,(c1-c0)*8,16,K)
    T=[[(0,3,5),(4,1,7)],[(2,2,6),(6,4,4)],[(0,4,4),(2,1,7),(6,3,5)]]
    for c in range(c0,c1):
        for x,y,h in T[(c*7)%3]: r(c*8+x,184+y,2,h,G)
        r(c*8,192,8,1,G)
        if c%3==0: r(c*8+2,195,2,2,G)
        if c%4==1: r(c*8+4,197,2,1,BR)

def thing(L,col,row,art,key,bg):                    # an apple or a diamond, two cells; the program knows them by the table in LV
    w=[[L.p.p[row*8+y][x] for x in range(c*8,c*8+8)] for c in (col,col+1) for y in range(8)]
    L.p.rect(col*8,row*8,16,8,bg); L.p.art(col*8,row*8,art,key); L.extra['things'].append((col,row,w))
def nomice(L): L.mice=[(0,0,0,0)]*2; L.foes=[('MOUSE1',0,1,0,0)]*2
want=lambda n: len(sys.argv)<2 or n in sys.argv
def deer():
    q=random.Random(12); BANDS=[(0,K,DG,O),(2,SKY,K,BR),(23,K,G,BR)]
    p=Pic(BANDS,hires_rows=(0,1)); L=Level(p,12,'deer'); r=p.rect; L.kind=4
    # far away: a dark wood, the picket fence
    for x in range(56,320,2):
        u=x%64*math.pi/32; h=int(min(8,(x-56)/3)+5*math.sin(u)+4*math.sin(u*3+1)+3*((x%64*7)%3)); r(x,150-h//2*2,2,34+h//2*2,K)
    for x in range(48,320,16): r(x+4,160,4,24,W); r(x+4,159,2,1,W)
    r(48,166,272,2,W); r(48,168,272,1,K); r(48,177,272,2,W)
    # the grill: a black kettle on three legs, glowing
    r(10,144,28,2,K); r(8,146,32,10,K); r(12,156,24,4,K); r(16,160,16,2,K)
    r(10,145,28,2,R); r(12,147,24,1,Y)
    for x in range(12,36,8): r(x,150,4,2,R)
    for x in (12,34): r(x,162,2,22,K)
    r(22,162,2,22,K); r(14,176,20,1,K)
    r(40,148,6,2,BR)
    L.stand(18,1,5)
    FL=[["........",".....Y..","....YY..",".Y..YYY.","YY.YYYY.","YYYYYbYY","YbYYbbYY","bbYbbbbY"],["..Y.....","..YY....",".YYY....",".YYYY..Y","YYbYY.YY","YYbbYYYY","YbbbYbYY","bbbbbbbY"]]
    ch=lambda z:bytes(sum({'.':0,'b':2,'Y':3}[k]<<(6-2*i) for i,k in enumerate(q)) for q in z)
    L.ring=[ch([z[a:a+4] for z in f]) for f in FL for a in (0,4)]+BIG; L.star=4
    for c in range(4): p.art(8+c*8,17*8,[z[c%2*4:c%2*4+4] for z in FL[c//2]],{'b':BR,'Y':Y})
    # the birch: white trunk with black marks, thin dark branches
    def birch(x,top,w):
        for y in range(top,184):
            ww=w if y>90 else w-2 if y>50 else w-4
            r(x,y,ww,1,W); r(x+ww-2,y,2,1,K if (y*3)%5 else W)
        for y in range(top+4,184,11):
            n=(y//11*2)%6; r(x+n%4,y,4,2,K); 
        r(x,178,2,6,K)
    birch(152,20,10)
    def branch(x0,x1,row,leaves=True):              # a board of bark that carries him
        y=row*8; r(x0,y,x1-x0,3,BR); r(x0,y+3,x1-x0,1,K)
        for x in range(x0+4,x1-4,12): r(x,y+1,4,1,K)
        L.stand(row,x0//8,(x1+7)//8)
        for x in range(x0,x1,6):
            h=5+(x*5)%9
            if leaves: r(x+2,y+4,2,h,K if (x//6)%3 else BR); r(x+(x//6)%2*4,y+5+h//2,2,2,G); r(x+2,y+4+h,2,2,G)
    branch(112,152,15); branch(162,208,10); branch(104,152,7); branch(162,192,5)
    r(150,120,4,4,BR); r(150,56,4,4,BR)
    # the apple tree: a thick bent trunk and a big crown, bare enough to see the apples
    for y in range(104,184):
        x=272+int(5*math.sin(y/14))//2*2; w=16+max(0,(y-168))//2*2; r(x-w//2+8,y,w,1,BR); r(x-w//2+8,y,2,1,K); r(x+w//2+6,y,2,1,K)
        if y%7==0: r(x+4,y,6,1,K)
        if y%11==3: r(x+10,y,2,4,K)
    crown(p,oval(35,10,6.2,4.2)+oval(30.5,12,3.4,2.2)+oval(37,12.5,3,2.5))
    def bough(x0,x1,row):
        y=row*8; r(x0,y,x1-x0,4,BR); r(x0,y+4,x1-x0,1,K); L.stand(row,x0//8,(x1+7)//8)
        for x in range(x0+6,x1,14): r(x,y+1,6,1,K)
    bough(224,320,14); bough(240,312,10)
    moon(p,60,44,11)
    stars(p,r,q,free(p,range(2,16)),58)
    grass(p,q); L.stand(23,0,40,2)
    # windfalls under the tree, for the deer
    for x in (240,296): r(x,180,6,4,R); r(x+2,180,2,1,W)
    fit(p)
    put(L,'bone',21,3,SKY); put(L,'bone',14,5,SKY); put(L,'bone',14,13,SKY); put(L,'apple',36,8,K); put(L,'apple',30,12,K); put(L,'sausage',1,16,SKY)
    L.extra=dict(things=[],thin=[]); nomice(L); L.write(BANDS[1][1:],BANDS[2][1:],(60,23))

def tree():
    q=random.Random(13); BANDS=[(0,K,DG,O),(2,SKY,K,BR),(23,K,G,BR)]
    p=Pic(BANDS,hires_rows=(0,1)); L=Level(p,13,'tree'); r=p.rect; L.kind=5; L.extra=dict(things=[],thin=[]); L.ring=BIG; L.star=0
    # the other gardens, far below
    for x in range(0,320,2):
        u=x%64*math.pi/32; h=int(6+5*math.sin(u)+4*math.sin(u*3+1)+3*((x%64*7)%3))//2*2; r(x,168-h,2,16+h,K)
    for x in (16,56,232,280): r(x+2,174,4,4,Y)
    crown(p,oval(20,5.5,15.5,3.4)+oval(7,8,6.5,3.2)+oval(33,8.5,6.4,3.4)+oval(20,9,9,3)+oval(5,13.5,4.6,2.6)+oval(35.5,14,4.2,2.4))
    # the trunk: wide at the foot, with bark on whole cells
    BARK=[["bbbK","bbbb","Kbbb","bKbb","bbbb","bbbK","bbKb","bbbb"],["bbbb","bKKb","bbbb","bbbb","KKbb","bbbb","bbbK","bbbb"]]
    for row in range(5,23):
        c0,c1=(18,22) if row<19 else (17,23) if row<22 else (16,24)
        for c in range(c0,c1): p.art(c*8,row*8,BARK[(c*3+row)%2],{'b':BR,'K':K})
        r(c0*8,row*8,2,8,K); r(c1*8-2,row*8,2,8,K)
    r(152,120,12,12,K); r(154,122,8,8,BR); r(156,124,4,5,K)                       # an old knot hole
    def bough(c0,c1,row,thin=False):
        y=row*8; r(c0*8,y,(c1-c0)*8,3 if thin else 5,BR); r(c0*8,y+(3 if thin else 5),(c1-c0)*8,1,K)
        for c in range(c0,c1): r(c*8+2,y+1,4,1,K) if (c+row)%2 or thin else r(c*8+4,y+3,4,1,K)
        L.stand(row,c0,c1)
        if thin: L.extra['thin'].append((row,c0)); assert c1-c0==4
    for a in ((22,31,18),(7,18,14),(22,33,10),(2,9,9),(11,18,6),(24,31,5),(33,39,14)): bough(*a)
    bough(1,5,17,True); bough(35,39,10,True); bough(3,7,5,True); bough(12,16,18,True)
    moon(p,300,32,10)
    stars(p,r,q,free(p,range(2,20)),44)
    grass(p,q); L.stand(23,0,40,2)
    fit(p)
    for c,row in ((9,12),(24,16),(29,8),(13,4),(36,12),(4,7),(27,3),(2,15)):
        dark=p.regs(row)[1] if any(v in (G,K) for y in range(8) for v in p.p[row*8+y][c*8:c*8+16]) else SKY
        thing(L,c,row,[z.replace('K','.') for z in APPLE],{'R':R},dark)
    put(L,'bone',4,3,SKY); put(L,'bone',36,8,K); put(L,'bone',14,11,SKY); put(L,'bone',35,17,SKY); put(L,'bone',28,13,SKY)
    nomice(L); L.write(BANDS[1][1:],BANDS[2][1:],(20,23))

def roof():
    q=random.Random(14); BANDS=[(0,K,DG,O),(2,SKY,K,DG),(10,DG,K,MG)]
    p=Pic(BANDS,hires_rows=(0,1)); L=Level(p,14,'roof'); r=p.rect; L.kind=6; L.split=10*8+49; L.extra=dict(things=[],thin=[])
    # smoke, for later: two chars that roll upwards
    L.ring=[bytes([0,0x18,0x3c,0x76,0x3e,0x5c,0x18,0]),bytes([0x40,0x81,0xc3,0xe1,0x82,0xc3,0x01,0x10])]+BIG; L.star=2
    # tiles
    for row in range(10,23):
        for c in range(40):
            for y,z in enumerate(("K..m","K...","K...","K...","K...",".K.K","..K.","....") if row%2 else ("..Km","..K.","..K.","..K.","..K.",".K.K","K...","....")): p.art(c*8,row*8+y,[z],{'K':K,'m':MG})
    r(0,184,320,16,K); r(0,184,320,1,MG); r(0,187,320,1,DG); r(0,190,320,1,MG)      # the gutter
    for x in range(24,320,64): r(x,184,4,8,MG); r(x+1*2,184,2,8,K)
    L.stand(23,0,40,2)
    # the slanting end of the roof, sky beside it
    for y in range(80,184):
        e=44-(y-80)*36//104//2*2; r(0,y,e//2*2,1,B); r(e//2*2,y,4,1,K); 
    # ridge
    r(40,80,280,6,K); r(40,80,280,1,DG)
    for x in range(48,320,16): r(x,81,2,5,MG)
    r(40,80,280,1,MG); L.stand(10,5,40)
    # chimney, dark sheet metal, open at the top
    r(176,40,48,40,K); r(172,40,56,5,K); r(174,41,52,1,DG)
    for y in range(48,80,8): r(178,y,44,1,DG)
    for y in range(48,80,8):
        for x in range(180+(y//8%2)*8,220,16): r(x,y,2,8,DG)
    r(184,40,32,8,K); L.stand(5,22,23); L.stand(5,27,28)
    # antenna
    r(84,24,2,56,K); 
    for y,a,b in ((48,64,104),(32,72,96)): r(a,y,b-a,2,K); [r(x,y-3,2,8,K) for x in range(a,b,8)]
    L.stand(6,8,13)
    # skylights, somebody is still up
    for c in (12,17):
        r(c*8,112,32,32,K); r(c*8+4,115,24,26,Y); r(c*8+14,115,4,26,K); r(c*8+4,127,24,1,K); r(c*8,112,32,2,MG); L.stand(14,c,c+4)
    # the sweep's ladder
    r(200,86,2,98,K); r(222,86,2,98,K); r(202,86,2,98,MG); r(220,86,2,98,MG)
    for y in range(92,184,8): r(200,y,24,2,K); r(204,y,16,1,MG)
    # snow rails
    for c0,c1,row in ((30,37,14),(4,11,18),(24,33,18),(35,40,19)):
        y=row*8; r(c0*8,y,(c1-c0)*8,8,DG); r(c0*8,y,(c1-c0)*8,1,W); r(c0*8,y+1,(c1-c0)*8,1,K); r(c0*8,y+4,(c1-c0)*8,1,W); r(c0*8,y+5,(c1-c0)*8,1,K)
        for c in range(c0,c1): r(c*8+2,y+1,2,7,K)
        L.stand(row,c0,c1)
    moon(p,276,32,10)
    stars(p,r,q,free(p,range(2,10)),46)
    fit(p,(Y,W,B,R))
    put(L,'bone',9,4,SKY); put(L,'bone',35,8,SKY); put(L,'bone',14,12,DG); put(L,'bone',32,12,DG); put(L,'bone',5,16,DG); put(L,'sausage',36,17,DG)
    nomice(L); L.write(BANDS[1][1:],BANDS[2][1:],(60,23))

GEMA=["..KKKK..",".KccccK.","KcWWcccK","cWWccccc","KccccccK",".KccccK.","..KccK..","...KK..."]
def chimney():
    q=random.Random(15); BANDS=[(0,K,DG,O),(2,DG,BR,W)]
    p=Pic(BANDS,hires_rows=(0,1)); L=Level(p,14,'chimney'); L.file='l14b'; r=p.rect; L.kind=7; L.extra=dict(things=[],thin=[])
    def bricks(c0,c1,r0,r1):
        for row in range(r0,r1):
            for c in range(c0,c1):
                for y in range(8):
                    if y in (3,7): continue
                    o=(y//4)*4; r(c*8,row*8+y,8,1,BR); r(c*8+(o if c%2 else (o+4)%8 if False else o),row*8+y,2,1,K if c%2 or o else BR)
    bricks(0,7,2,23); bricks(33,40,2,23)
    for row in range(2,23):
        r(54,row*8,2,8,K); r(264,row*8,2,8,K); L.stand(row,0,7,3); L.stand(row,33,40,3)
    # soot that hangs on the walls
    for row in range(3,23,2): r(56,row*8+(row%4),2,5,BR); r(262,row*8+2+(row%4),2,4,BR)
    # the sky, far up
    r(128,16,64,6,B); 
    for x,y in ((136,18),(152,17),(176,19)): p.p[y][x]=W; p.p[y][x+1]=W
    # the seconds that are left: a digit of 3 x 5 cells
    for row in range(3,8):
        for c in range(18,21): p.art(c*8,row*8,["RRRR"]*7+["...."],{'R':R})
    def ledge(c0,c1,row):
        bricks(c0,c1,row,row+1); r(c0*8,row*8,(c1-c0)*8,1,W); r(c0*8,row*8+7,(c1-c0)*8,1,K); L.stand(row,c0,c1)
    for a in ((7,12,8),(28,33,8),(16,24,12),(7,12,16),(28,33,16),(14,18,20),(22,26,20)): ledge(*a)
    for c in range(40): 
        for x,y in (((0,1),(4,0),(6,3)),((2,0),(4,2)),((0,0),(2,3),(6,1)))[c*7%3]: r(c*8+x,184+y,2,2,BR)
        if c%5==2: r(c*8+2,186,4,1,R)
    r(56,184,208,1,BR); L.stand(23,0,40,2)
    for i,(c,row,k) in enumerate(((8,6,B),(30,6,B),(10,3,B),(28,3,B),(17,10,R),(21,10,B),(8,14,R),(30,14,R),(13,13,B),(25,13,B),(15,18,R),(23,18,R),(9,21,R),(29,21,R))): thing(L,c,row,[z.replace('K','.') for z in GEMA],{'c':k,'W':W},DG)
    nomice(L); L.write(BANDS[1][1:],BANDS[1][1:],(148,4))
if __name__=='__main__':
    for f in (deer,tree,roof,chimney):
        if want(f.__name__): f()
