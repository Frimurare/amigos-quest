"""The shrimp tank, group 10, the last levels under water: 20 the tank, 21 the cave in the dark, 22 the lair of the dragonfly nymph. After Ulf's photo
(ref/shrimp-tank.jpg). See src/aqua.asm and tools/aquaspr.py. Attributes: 3 rock, 7 rock far from the water, 4 air to breathe, 8 seen in the dark."""
import math,random
from c64pic import Pic
from level import *
from yard import nomice,put,fit,crown,oval
from bed import snap
B2='../build/'; N=13
RA=["..W.",".W.W","..W.","....","W...","....","..L.",".L.L","..L.","....",".W..","W.W.",".W..","...L","....","L..."]
RB=["....","..W.","....","....","L...","....","....","...W","....",".L..","....","....","W...","....","..L.","...."]
SU=["....","WW..","LLWW","..LL","....",".L..","....","...."]
SHUT=["KKKKKKKK","KFKKLKKF","FKFKLKFK","KKFLKKFK","KFKLKFKK","KKFLKFKK","FKKKFLKF","KFKKFLFK","KKFFKLKF","KFKKLFKK","FKKKLKFK","KFKLKKFK","KKFLKFKK","KFKLKKFK","FKFKLKKF","KKKKKKKK"]
OPEN=["KKKKKKKK","KKKKKKKK","KKKKKKKK","KKKKKKKK","KKKKKKKK","KWWKKWWK","KWKKKWKK","KWWKKWWK","KKKKKKKK","KKKKKKKK","KKKKKKKK","KFKKKKKK","KKKKKKKK","KKKKKFKK","KKKKKKKK","KKKKKKKK"]
CODE={'.':0,'K':1,'L':2}
enc=lambda t: bytes(sum(CODE.get(ch,3)<<(6-2*i) for i,ch in enumerate(z)) for z in t)
four=lambda t: [enc([z[c*4:c*4+4] for z in t[w*8:w*8+8]]) for w in (0,1) for c in (0,1)]
RING=[enc(RA[:8]),enc(RA[8:]),enc(RB[:8]),enc(RB[8:]),enc(SU)]+four(SHUT)+four(OPEN)
AIR1=[".CC.","C..C","CK.C","C..C","C..C","C..C",".CC.","...."]; AIR0=["....","....","....","....",".C..","....","....","...."]
def tile(p,c,row,t,free=W):
    b,m1,m2=p.regs(row); p.rect(c*8,row*8,8,8,b); p.art(c*8,row*8,t,{'K':m1,'L':m2,'W':free,'F':free})
def column(p,L,c,r0,r1,ring,o=0):
    for row in range(r0,r1+1):
        tile(p,c,row,ring[:8] if (row+o)%2 else ring[8:])
        for x in (c-1,c,c+1):
            if L.attr[row*40+x]==0: L.attr[row*40+x]=4
def disc(p,cx,cy,rx,ry,c,edge=None):
    for y in range(int(cy-ry),int(cy+ry)+1):
        for x in range(int(cx-rx)//2*2,int(cx+rx)+2,2):
            d=((x+1-cx)/rx)**2+((y+.5-cy)/ry)**2
            if d<1: p.rect(x,y,2,1,edge if edge is not None and d>.72 else c)
def leaf(p,x,y,d):                                  # a loose leaf, one cell
    t=[".KKK","KGLL","KLGG","KGGL",".KGG","..KK","....","...."]; p.art(x//8*8,y//8*8,t if d>0 else [z[::-1] for z in t],{'K':K,'G':G,'L':N})
PL=[["....","...K","..KG",".KGL","KGLG","KGGL",".KGG","..KK"],["....","KKKK","LGGK","GLGG","GGLK","GKKK","K...","...."]]
PR=[[z[::-1] for z in PL[0]],[z[::-1] for z in PL[1]]]; ST=["KGLK"]*3+["KGGK"]+["KLGK"]*4
def plant(p,c,r0,r1,o=0):                           # a stem with leaves, cell by cell: few characters
    for row in range(r0,r1+1):
        k={'K':K,'G':G,'L':N}
        p.art(c*8,row*8,ST if row>r0 else ["....",".KK.","KGLK"]+ST[3:],k)
        if (row+o)%2==0 and row<r1: p.art((c-1)*8,row*8,["....","KKK.","GLLK","LGGG","GGLL","KGGG",".KKK","...."],k)
        elif row<r1: p.art((c+1)*8,row*8,[z[::-1] for z in ["....","KKK.","GLLK","LGGG","GGLL","KGGG",".KKK","...."]],k)
def bush(p,x,y0,y1,ph=0):                           # a stem that sways, with round leaves in pairs
    A=["...KKKK.",".KKGGLLK","KGGLLLGK","KGLLGGGK",".KGGGGK.","..KKKK.."]
    dx=lambda y: int(round(2.4*math.sin((y+ph)/10.2)))*2
    for y in range(y0,y1): p.rect(x+dx(y)-2,y,6,1,K)
    for y in range(y0,y1): p.rect(x+dx(y),y,2,1,G if y%4 else N)
    k={'K':K,'G':G,'L':N}; n=0
    for y in range(y0-2,y1-9,8):
        d=dx(y+3); p.art(x+d+2,y,A,k) if n%2==0 else p.art(x+d-16+2,y,[z[::-1] for z in A],k); n+=1
def airbar(p,L):
    for i,t in enumerate((["....",".WW.","W..W","W..W","WWWW","W..W","W..W","...."],["....","WWW.",".W..",".W..",".W..",".W..","WWW.","...."],["....","WWW.","W..W","W..W","WWW.","W.W.","W..W","...."])): p.art((14+i)*8,16,t,{'W':W})
def moving(L,p,names,bands):                        # the cells the program puts in by itself
    T={}; z=Pic([(0,)+bands])
    SH={'sha':["R......R",".R....R.",".RRRRRR.","RRRRRRRL","RRRRRRKR",".RRRRRR.",".R.R.R..","R.R.R..."],'shb':["......R.","R....R..","RRRRRRR.","RRRRRRRL",".RRRRRKR","..RRRRR.","..R.R.R.",".R.R.R.."]}
    for n in names:
        if n in ('aio','ain'): a=AIR1 if n=='aio' else AIR0; w,h,bg=1,1,K
        elif n[:2]=='sh': a=SH[n[:3]]; a=[y[::-1] for y in a] if n[3:]=='l' else a; w,h,bg=2,1,bands[0]
        elif n=='dk0': a=["KKKK"]*8; w,h,bg=1,1,K
        elif n=='dk1': a=["KKKK","KBKK","KKKK","KKKB","KKKK","BKKK","KKKK","KKBK"]; w,h,bg=1,1,K
        elif n[:2]=='hy': a=HY[n]; w,h,bg=2,2,bands[0]
        z.rect(0,0,320,24,bg); z.art(0,0,a,{'K':K,'W':W,'C':C,'R':R,'B':B,'L':N,'G':G,'P':P}); T[n]=snap(z,0,0,w,h)
    L.tiles={k:v for k,v in T.items()}
ONOFF=[]
def tiles_out(L,tag):
    o=''; ONOFF.append((L.tnum['aio'][0][0],L.tnum['ain'][0][0]))
    for n,(a,b) in L.tnum.items():
        if n not in ('aio','ain'): o+=f'{tag}{n}_c'.ljust(8)+' !byte '+','.join(map(str,a))+'\n'
    return o
HY={'hya':["........","........","........","........","........","........","........","...KK...","..KGGK..",".KGLLGK.",".KGGGGK.",".KGLGGK.",".KGGGGK.","KGGGLGGK","KGGGGGGK","KKKKKKKK"],
    'hyb':["L..L..L.",".L.L.L..",".LKLKL.L","L.LLLLL.",".LLGGLL.","..KGGK..","L.KLGK.L",".LKGGKL.","..KGLK..","..KGGK..","..KLGK..","..KGGK..",".KGGGGK.","KGGGLGGK","KGGGGGGK","KKKKKKKK"],
    'hyc':[".L..L..L","..L.L.L.","L.LKLKL.",".LLLLL.L",".LLGGLL.",".LKGGK..","..KLGKL.","L.KGGK.L","..KGLK..","..KGGK..","..KLGK..","..KGGK..",".KGGGGK.","KGGGLGGK","KGGGGGGK","KKKKKKKK"]}
def tank():
    q=random.Random(20); BANDS=[(0,K,DG,O),(2,B,K,N),(22,BR,K,O)]
    p=Pic(BANDS,hires_rows=(0,1)); L=Level(p,20,'tank'); r=p.rect; L.kind=16; L.ring=RING; L.water=36; L.split=225
    r(0,16,320,20,K); airbar(p,L)
    # the lamp in the lid: white, pink and blue
    for i in range(40): r(i*8,29,8,4,(W,W,W,R,P,W,W,C,C,W)[i%10]); r(i*8,33,8,2,(P,C)[i//5%2]) if False else None
    for c in range(40): tile(p,c,5,SU); L.attr[5*40+c]=4
    # the pump on the left, bubbles
    for row in range(6,22): p.art(0,row*8,["KGGGKGGGKK..","KGGGKGGGKK..","KKKKKKKKKK..","KGLGKGGGKK..","KGLGKGGGKK..","KGLGKGGGKK..","KKKKKKKKKK..","KGGGKGGGKK.."],{'K':K,'G':G,'L':N})
    column(p,L,5,6,20,RA); column(p,L,24,8,21,RB); column(p,L,25,8,21,RB,1)
    # the plants
    bush(p,84,92,176); bush(p,124,68,146,16); bush(p,172,108,176,32); bush(p,240,62,112,8); bush(p,300,66,118,24)
    for x,y in ((112,48),(136,56),(232,48),(248,56),(288,56),(304,48)): leaf(p,x,y,1); leaf(p,x-8,y+8,-1)
    # the mossy cave, its mouth is stopped up with roots
    crown(p,[(c,w) for c,w in oval(33.5,22.5,6.6,7.6) if w<22])
    for row in range(18,22):
        for c in range(31,36): r(c*8,row*8,8,8,K)
    p.art(256,152,SHUT,{'K':K,'L':N,'F':G}); L.exit=(132,154)
    # the ground
    SO=[[(q.randrange(4)*2,q.randrange(8),q.choice((2,4)),q.choice((K,K,O))) for _ in range(4)] for _ in range(5)]
    for row in (22,23,24):
        for c in range(40):
            for x,y,w,k in q.choice(SO): r(c*8+x,row*8+y,min(w,8-x),1,k)
            if row==22: r(c*8,176,8,1,G); r(c*8,177,8,1,K)
    for c in (4,7,12,17,19,23,28): r(c*8+2,170,2,6,G); r(c*8+4,172,2,4,N); r(c*8,173,2,3,G)
    for c in range(40): L.stand(22,c,c+1,3); L.stand(23,c,c+1,3)
    for row in range(6,22): L.stand(row,0,3,3)
    for c in range(40): L.attr[6*40+c]=L.attr[6*40+c] or 4
    fit(p,(W,R,G,P,C))
    put(L,'bone',11,7,B); put(L,'bone',12,20,B); put(L,'bone',35,12,B); put(L,'bone',27,13,B); put(L,'sausage',7,20,B)
    moving(L,p,('aio','ain','shar','shbr','shal','shbl'),(B,K,N)); nomice(L); L.write(BANDS[1][1:],BANDS[2][1:],(140,5))
    return tiles_out(L,'t')
class Rock:                                         # rock with the water cut out of it
    def __init__(s,n,name,bg,free,cuts,seed):
        s.B=[(0,K,DG,O),(2,bg,K,N),(23,bg,K,N)]; s.p=Pic(s.B,hires_rows=(0,1)); s.L=Level(s.p,n,name); s.q=random.Random(seed); s.bg=bg; s.free=free
        s.L.ring=RING; s.L.water=1; s.wet=[[False]*40 for _ in range(25)]
        for c0,r0,c1,r1 in cuts:
            for row in range(r0,r1+1):
                for c in range(c0,c1+1): s.wet[row][c]=True
    def solid(s,c0,r0,c1,r1):
        for row in range(r0,r1+1):
            for c in range(c0,c1+1): s.wet[row][c]=False
    def draw(s):
        q=s.q; p=s.p; T=[[(q.randrange(4)*2,q.randrange(8),q.choice((2,2,4))) for _ in range(6)] for _ in range(6)]
        for row in range(2,25):
            for c in range(40):
                X,Y0=c*8,row*8
                if s.wet[row][c]: p.rect(X,Y0,8,8,s.bg); continue
                near=[(cc,rr) for rr in range(row-1,row+2) for cc in range(c-1,c+2) if 0<=cc<40 and 2<=rr<25 and s.wet[rr][cc]]
                s.L.attr[row*40+c]=3 if near else 7; p.rect(X,Y0,8,8,K)
                if row==2: continue
                for x,y,w in (T[0] if near else q.choice(T[:4])): p.rect(X+x,Y0+y,min(w,8-x),1,s.free)
                if not near: continue
                for y in range(8):
                    for x in range(0,8,2):
                        px,py=X+x+1,Y0+y+.5; d=min(math.hypot(max(cc*8-px,0,px-cc*8-8),max(rr*8-py,0,py-rr*8-8)) for cc,rr in near)
                        e=1.2+((x*3+y*5)%7<2)
                        if d<e: p.rect(X+x,Y0+y,2,1,K)
                        elif d<e+2.4: p.rect(X+x,Y0+y,2,1,s.free)
    def moss(s,cells):                              # it glows
        for c,row in cells:
            for x,h in ((0,3),(2,5),(4,2),(6,4)): s.p.rect(c*8+x,row*8,2,h,N) if s.wet[row][c] else None
    def weed(s,c,row,h):                            # glowing weed from the ground
        x=c*8+2
        for i in range(h*8): u=int(1.5*math.sin(i/4))*2; s.p.rect(x+u,row*8+7-i,2,1,N); s.p.rect(x+u+(2 if i//4%2 else -2),row*8+7-i,2,1,G) if i%4==1 else None
LAMP=["..KKKK..",".KLLLLK.","KLWWLLLK","KLWLLLLK","KLLLLLLK","KLLLLLLK",".KLLLLK.","KKKKKKKK","L.L..L.L","L..L.L..",".L.L..L.",".L..L.L.","L..L..L.","L...L..L","...L....","........"]
def cave():
    s=Rock(21,'cave',B,P,((1,4,9,9),(5,8,8,20),(5,17,18,21),(14,9,18,20),(10,5,24,8),(20,5,24,14),(20,12,30,15),(27,4,30,15),(27,4,38,8),(35,5,38,20),(22,18,38,21),(1,13,4,20)),21)
    p,L=s.p,s.L; L.kind=17; s.wet[19][4]=True; s.draw(); airbar(p,L)
    for c,row in ((3,4),(5,4),(12,5),(18,5),(22,5),(33,4),(36,4),(16,9),(24,18),(29,18),(33,18),(2,13)): s.moss([(c,row)])
    for c,row,h in ((9,21,1),(17,21,2),(28,15,1),(38,21,2),(25,21,1),(2,20,2)): s.weed(c,row,h)
    column(p,L,12,5,8,RA); column(p,L,37,13,21,RB); column(p,L,2,4,9,RA)
    LAMPS=[(7,14),(16,13),(22,8),(31,5),(31,18)]; HYD=[(12,20),(24,14),(34,7),(27,20)]
    for c,row in LAMPS: p.art(c*8,row*8,LAMP,{'K':K,'L':N,'W':W})
    for c,row in HYD: p.art(c*8,row*8,HY['hya'],{'K':K,'L':N,'G':G})
    p.rect(22*8,18*8,8,32,K) if False else None
    p.art(37*8,5*8,SHUT,{'K':K,'L':N,'F':G}); L.exit=(150,44)
    for c0,row in LAMPS+HYD+[(37,5)]:
        for i in (0,1):
            for j in (0,1): L.attr[(row+j)*40+c0+i]=8
    fit(p,(W,G,P,C))
    for c,row in ((2,19),(6,20),(27,13),(23,20)): put(L,'bone',c,row,B)
    moving(L,p,('aio','ain','dk0','dk1','hya','hyb','hyc'),(B,K,N)); nomice(L); L.write(s.B[1][1:],s.B[2][1:],(20,8))
    return tiles_out(L,'c')+''.join(f'{n}_x  !byte '+','.join(str(c) for c,_ in z)+f'\n{n}_y  !byte '+','.join(str(w) for _,w in z)+f'\nN{n.upper()} = {len(z)}\n' for n,z in (('lmp',LAMPS),('hyd',HYD)))
def lair():
    s=Rock(22,'lair',BR,G,((1,4,38,21),),22)
    s.solid(1,4,4,5); s.solid(35,4,38,6); s.solid(13,17,16,21); s.solid(14,15,15,16); s.solid(25,4,28,8); s.solid(26,9,27,10); s.solid(29,19,38,21); s.solid(33,17,38,18); s.solid(1,20,6,21); s.solid(19,20,22,21); s.solid(1,11,5,12)
    p,L=s.p,s.L; L.kind=18; s.draw(); airbar(p,L)
    for c,row in ((6,4),(11,4),(17,4),(22,4),(31,4),(2,6),(4,13),(36,7)): s.moss([(c,row)])
    for c,row,h in ((9,21,3),(11,21,2),(24,21,4),(27,21,2),(34,16,2),(5,19,2)): s.weed(c,row,h)
    column(p,L,8,6,21,RA); column(p,L,31,5,18,RB)
    # what is left of its meals: empty shells
    for x,y in ((20,150),(196,152)): p.art(x,y,["..WWWW..",".W.W.W.W","W.W.W.W.","W......."],{'W':W})
    fit(p,(W,G,P,C))
    put(L,'bone',2,9,BR); put(L,'bone',18,11,BR); put(L,'bone',35,15,BR); put(L,'sausage',20,18,BR)
    moving(L,p,('aio','ain'),(BR,K,N)); nomice(L); L.write(s.B[1][1:],s.B[2][1:],(20,18))
    return tiles_out(L,'l')
if __name__=='__main__':
    o='; made by tools/aqua.py\n'+tank()+cave()+lair(); o+='hy_c = chya_c\na_on    !byte '+','.join(str(a) for a,_ in ONOFF)+'\na_off   !byte '+','.join(str(b) for _,b in ONOFF)+'\n'; open(B2+'aqua_tiles.inc','w').write(o)
