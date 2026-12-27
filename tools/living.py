"""The living room, group 8: level 18 and the last bonus room, the moon on the television. After Ulf's photo (ref/livingroom.jpg) and his wishes TG 20812: no
christmas. See src/living.asm and tools/livspr.py."""
import math,random
from c64pic import Pic
from level import *
from yard import nomice,put,fit,thing,GEMA
from bed import snap
B2='../build/'
def disc(p,cx,cy,rx,ry,c,edge=None):
    for y in range(int(cy-ry),int(cy+ry)+1):
        for x in range(int(cx-rx)//2*2,int(cx+rx)+2,2):
            d=((x+1-cx)/rx)**2+((y+.5-cy)/ry)**2
            if d<1: p.rect(x,y,2,1,edge if edge is not None and d>.8 else c)
LEAF=["...KKK..","..KMMMK.",".KMMMKMK","KMMMKMMK","KMKKMMMK",".KMMMMK.","..KKKK..","........"]
BERRY=["........","........",".KK..KK.","KMMKKMMK","KMMKKMMK",".KK..KK.","........","........"]
FLOWER=["..KWWK..",".KWWWWK.","KWKWWKWK","WWWKKWWW","WWKMMKWW","WWKMMKWW","WWWKKWWW","KWKWWKWK",".KWWWWK.","..KWWK..","...KK...","...KK...","...KK...","..KK....","..KK....","........"]
BUD=["........"]*4+["...KK...","..KMMK..","..KMMK..",".KMMMMK.",".KMKKMK.",".KMMMMK.","..KMMK..","...KK...","...KK...","...KK...","..KK....","..KK...."]
FLAME=["...R....","...RR...","...RR.R.","..RRR.R.",".RRRRRR.",".RRRRRR.","RRRRRRRR","RRRRRRRR","YYYYYYYY","YYYYYYYY","YYYWYYYY","YYWWYYWY","YYWWYWWY","YWWWWWWY","YWWWWWWY","YYYYYYYY"]
FL=[(16,12),(17,8),(27,10),(11,6)]                  # the flowers: column, row he stands on
TVC,TVR=30,9                                        # the screen of the television, 6 x 6 cells
def living():
    BANDS=[(0,K,DG,O),(2,LG,K,MG),(23,BR,K,O)]
    p=Pic(BANDS,hires_rows=(0,1)); L=Level(p,18,'living'); r=p.rect; L.kind=13
    r(0,16,320,4,W); r(0,20,320,1,K)
    # the lamp rail under the ceiling
    r(228,21,4,5,K); r(208,26,48,2,K)
    for x in (208,228,248): r(x,28,4,3,K); r(x-2,31,8,4,Y); r(x-2,35,8,1,K)
    # the painted tree
    def line(x0,y0,x1,y1,w):
        n=int(max(abs(x1-x0)/2,abs(y1-y0)))
        for i in range(n+1): x=x0+(x1-x0)*i/n; y=y0+(y1-y0)*i/n; r(int(x)//2*2,int(y),w,max(1,w//3),K)
    pts=[(156,120),(154,110),(160,98),(158,86),(152,74),(156,62),(164,52),(160,42),(164,34)]
    for i,(u,v) in enumerate(zip(pts,pts[1:])): line(*u,*v,(12,12,10,10,8,8,8,6)[i])
    for a in ((160,110,180,106),(160,86,124,82),(160,60,180,57)): line(*a,6)
    def branch(c0,c1,row): r(c0*8,row*8,(c1-c0)*8,3,K); r(c0*8+4,row*8+3,(c1-c0)*8-8,1,MG); L.stand(row,c0,c1)
    branch(21,27,13); branch(9,16,10); branch(21,27,7)
    for c,row in ((21,12),(12,9),(22,6),(18,5)): p.art(c*8,row*8,LEAF,{'K':K,'M':MG})
    for c,row in ((24,14),(10,11),(24,8)): p.art(c*8,row*8,BERRY,{'K':K,'M':MG})
    for c,row in FL: p.art(c*8,row*8,FLOWER,{'W':W,'K':K,'M':MG})
    # the fireplace: pale bricks, the mantel, the hole with the fire
    for row in range(3,23):
        r(0,row*8,64,1,W)
        for x in range(8 if row%2 else 24,64,32): r(x,row*8,2,8,W)
    r(64,21,2,163,K)
    r(24,32,24,16,K); r(26,33,20,14,MG)
    for y in range(35,46,4): r(28,y,16,2,K)
    r(0,96,72,6,P); r(0,102,72,2,K); r(0,95,72,1,K); L.stand(12,0,9)
    r(8,120,48,64,K)
    for x in (16,32): p.art(x,160,FLAME,{'R':R,'Y':Y,'W':LG})      # the tips red, below that yellow: one colour in a cell
    r(16,176,32,4,R)
    r(0,80,16,15,K); r(2,80,12,14,R); r(0,80,16,2,K); r(6,64,2,16,K); p.art(0,56,LEAF,{'K':K,'M':G}); p.art(8,64,LEAF,{'K':K,'M':G})          # the plant
    r(50,82,4,13,Y); r(50,77,2,4,R); r(56,87,8,8,K); r(58,88,4,7,C)                                            # candle, mug
    # the sofa: a trampoline
    r(80,112,80,72,K); r(82,113,76,30,MG); r(118,114,2,28,K); r(82,114,76,1,LG)
    for x in (72,152): r(x,128,16,56,K); r(x+2,129,12,50,MG)
    r(88,144,64,1,K); r(88,145,30,14,MG); r(120,145,32,14,MG); r(88,160,64,16,MG); r(88,146,30,1,LG); r(120,146,32,1,LG)
    r(88,177,64,7,LG); L.stand(18,11,19); L.stand(16,9,11); L.stand(16,19,21)
    # the table with the remote control
    r(176,152,56,2,K); r(176,154,56,5,R); r(176,159,56,1,K); L.stand(19,22,29)
    for x in (176,224): r(x,160,8,24,K); r(x+2,160,4,24,R)
    r(184,148,16,4,K); r(186,149,2,1,R); r(190,149,8,1,R)
    # the television, its bench
    def tv(k):
        r(232,64,64,60,K); r(234,65,60,57,MG); r(238,70,52,52,K); r(240,72,48,48,K)
        if k==0: 
            for c in range(6):
                for row in range(6):
                    for y in range(8):
                        for x in range(4):
                            if (x*7+y*5+x*y*3+(c+row)%2*3)%5<2: r((TVC+c)*8+x*2,(TVR+row)*8+y,2,1,W if (x+y)%3 else MG)
        if k==1:
            r(240,72,48,48,B); p.art(256,88,["......BB","....BLLL","B..BLLLL","LB.LLLLL"[:8],"LLBLLLLL","LLLLLLLL","LB.LLLLL","B...LLLL"],{'B':K,'L':LG}); p.art(272,88,["B.......","LLB.....","LLLLB...","LLKLLB..","LLLLLLB.","LLLLLK..","LLLLB...","LLB....."],{'B':K,'L':LG,'K':K})
            for x in (240,280): p.art(x,112,["..K.","K.K.","K.KK",".KK.","..K.","..K.",".KK.","..K."],{'K':K})
            r(248,80,2,2,LG); r(276,76,2,2,LG)
        if k==2:
            disc(p,264,96,21,21,W); disc(p,256,90,5,4,LG); disc(p,270,100,7,6,LG); disc(p,262,109,4,3,MG); disc(p,273,87,3,3,MG)
    r(258,124,12,8,K); r(248,132,32,4,K)
    r(232,136,72,48,K); r(234,137,68,3,MG); r(236,146,30,14,MG); r(270,146,30,14,MG); r(236,164,64,16,MG); r(240,150,8,2,G); r(280,150,8,2,R); L.stand(17,29,38); L.stand(8,29,37)
    T={}
    for k,n in enumerate(('tvn','tvf','tvm')): tv(k); fit(p,(W,B)); T[n]=[z for row in range(6) for z in snap(p,TVC,TVR+row,6,1)]
    # the curtain
    r(304,21,16,163,K)
    for x in (306,312): r(x,22,4,161,B)
    # the floor and the rug
    r(0,184,320,1,K)
    for y,o in ((191,0),(198,40)):
        r(0,y,320,1,K)
        for x in range(o,320,80): r(x,y-6,2,6,K)
    r(168,185,72,7,B); r(168,192,72,1,K)
    for x in range(168,240,8): r(x+2,187,4,3,K)
    L.stand(23,0,40,2)
    fit(p,(R,Y,W,P,G,B,C))
    put(L,'bone',3,11,LG); put(L,'bone',10,4,LG); put(L,'bone',24,5,LG); put(L,'bone',32,7,LG); put(L,'sausage',25,18,LG)
    # the cells the program puts in by itself
    q=Pic([(0,LG,K,MG)])
    for n,a in (('flo',FLOWER),('flb',BUD)): q.rect(0,0,16,16,LG); q.art(0,0,a,{'W':W,'K':K,'M':MG}); T[n]=[z for row in (0,1) for z in snap(q,0,row,2,1)]
    for n,a in (('fia',FLAME),('fib',[z[::-1] for z in FLAME[:8]]+[z[::-1] for z in FLAME[8:]])): q.rect(0,0,16,16,K); q.art(0,0,a,{'R':R,'Y':Y,'W':LG}); T[n]=[z for row in (0,1) for z in snap(q,0,row,2,1)]
    L.tiles=T; nomice(L); L.write(BANDS[1][1:],BANDS[2][1:],(200,23))
    o='; made by tools/living.py\n'
    for n,(a,b) in L.tnum.items():
        for lab,v in ((n+'_c',a),(n+'_k',b)):
            if n in ('flo','flb','fia','fib') and lab.endswith('_k'): continue
            for i in range(0,len(v),18): o+=(lab if i==0 else '').ljust(8)+'!byte '+','.join(map(str,v[i:i+18]))+'\n'
    o+='fl_col  !byte '+','.join(str(c) for c,_ in FL)+'\nfl_row  !byte '+','.join(str(w) for _,w in FL)+'\n'
    open(B2+'liv_tiles.inc','w').write(o)
def moon():
    BANDS=[(0,K,DG,O),(2,K,MG,LG)]
    p=Pic(BANDS,hires_rows=(0,1)); L=Level(p,18,'moon'); L.file='l18b'; L.kind=14; L.extra=dict(things=[],thin=[]); r=p.rect; q=random.Random(5)
    r(0,16,320,3,MG)                                # the frame of the television
    for i in range(34): r(q.randrange(0,160)*2,q.choice((28,44,61,77,93,109,125)),2,1,q.choice((W,W,LG)))
    disc(p,64,62,26,26,B)                           # the earth
    for x,y,rx,ry in ((54,52,10,6),(74,60,9,9),(60,76,12,5)): disc(p,x,y,rx,ry,LG)
    for y in range(36,90):
        for x in range(38,92,2):
            if p.p[y][x]!=K and ((x-54)/26)**2+((y-54)/26)**2>1.05: r(x,y,2,1,MG if p.p[y][x]==LG else K)
    for x in range(0,320,2):                        # hills far away, the ground with craters
        h=int(150-8*math.sin(x/31)-5*math.sin(x/13+1)); r(x,h,2,200-h,MG); r(x,h,2,1,LG)
    r(0,168,320,32,LG); r(0,168,320,1,W)
    for x,y,rx,ry in ((40,181,22,5),(120,192,30,5),(210,179,18,4),(276,192,26,5),(170,175,10,2),(300,175,12,2),(84,173,8,2)): disc(p,x,y,rx,ry,K); disc(p,x+2,y+1,rx-3,ry-1,MG)
    L.stand(21,0,40,2)
    y0=4                                            # the lander and a flag with a bone on it
    r(244,120+y0,40,24,K); r(246,121+y0,36,22,Y); r(252,108+y0,24,12,K); r(254,109+y0,20,11,LG); r(260,112+y0,8,5,K); r(244,130+y0,40,1,K)
    for x,d in ((246,-1),(278,1)):
        for i in range(20): r(x+d*(i//2)//2*2,144+y0+i,4,1,K if i%2 else LG)
        r(x+d*10-2,164+y0,10,2,K)
    r(258,144+y0,12,7,K); r(262,144+y0,4,20,MG)
    r(200,112,2,56,LG); r(202,112,32,20,R); p.art(206,118,BONE,{'K':R,'Y':LG})
    for row in range(3,8):                          # the seconds
        for c in range(36,39): r(c*8,row*8,8,7,R); r(c*8,row*8+7,8,1,K)
    fit(p,(B,Y,R,W))
    for i,(c,row) in enumerate(((2,15),(6,12),(12,12),(15,15),(18,12),(21,9),(24,12),(14,8),(3,4),(12,4),(18,5),(25,6),(31,5),(32,11))):
        thing(L,c,row,[z.replace('K','.') for z in GEMA],{'c':B if i in (8,9,10,12) else R,'W':LG},K)
    nomice(L); L.write(BANDS[1][1:],BANDS[1][1:],(20,21))
if __name__=='__main__': living(); moon()
