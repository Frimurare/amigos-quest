"""The living room by night, group 8: level 18 and the last bonus room, the moon in the television. After Ulf's photo (ref/livingroom.jpg) and his wishes TG 20812: no christmas."""
import math,random
from c64pic import Pic
from level import *
from yard import nomice,put,fit
def disc(p,cx,cy,rx,ry,c,edge=None):
    for y in range(int(cy-ry),int(cy+ry)+1):
        for x in range(int(cx-rx)//2*2,int(cx+rx)+2,2):
            d=((x+1-cx)/rx)**2+((y+.5-cy)/ry)**2
            if d<1: p.rect(x,y,2,1,edge if edge is not None and d>.8 else c)
LEAF=["...KKK..","..KMMMK.",".KMMMKMK","KMMMKMMK","KMKKMMMK",".KMMMMK.","..KKKK..","........"]
FLOWER=["...WW...","..WWWW..",".W.WW.W.","WWWWWWWW","WWWKKWWW","..KMMK..","..KMMK..","WWWKKWWW","WWWWWWWW",".W.WW.W.","..WWWW..","...WW..."]
BERRY=["........","........",".KK..KK.","KMMKKMMK","KMMKKMMK",".KK..KK.","........","........"]
FLAME=["...R....","...RR...","...RR.R.","..RRR.R.",".RRRRRR.",".RRRRRR.","RRRRRRRR","RRRRRRRR","YYYYYYYY","YYYYYYYY","YYYWYYYY","YYWWYYWY","YYWWYWWY","YWWWWWWY","YWWWWWWY","YYYYYYYY"]
def living():
    BANDS=[(0,K,DG,O),(2,LG,K,MG),(23,BR,K,O)]
    p=Pic(BANDS,hires_rows=(0,1)); L=Level(p,18,'living'); r=p.rect
    r(0,16,320,4,W); r(0,20,320,1,K)
    # the lamp rail under the ceiling
    r(150,21,4,5,K); r(128,26,48,2,K)
    for x in (128,150,172): r(x,28,4,3,K); r(x-2,31,8,4,Y); r(x-2,35,8,1,K)
    # the painted tree on its white panel: trunk, branches (he can stand on them), leaves, flowers
    def line(x0,y0,x1,y1,w):
        n=int(max(abs(x1-x0)/2,abs(y1-y0)))
        for i in range(n+1): x=x0+(x1-x0)*i/n; y=y0+(y1-y0)*i/n; r(int(x)//2*2,int(y),w,w//2,K)
    pts=[(172,144),(168,128),(156,116),(158,106),(170,96),(172,86),(160,76),(154,66),(162,54),(160,44)]
    for i,(u,v) in enumerate(zip(pts,pts[1:])): line(*u,*v,(12,12,10,10,8,8,8,6,6)[i])
    for a in ((160,114,196,105),(170,98,122,90),(160,80,196,73),(158,64,120,57)): line(*a,4)
    def branch(c0,c1,row): r(c0*8,row*8,(c1-c0)*8,3,K); L.stand(row,c0,c1)
    branch(22,27,13); branch(12,18,11); branch(21,27,9); branch(12,18,7)
    for c,row in ((24,12),(13,10),(26,8),(15,6),(22,7),(18,5)): p.art(c*8,row*8,LEAF,{'K':K,'M':MG})
    for c,row in ((26,12),(12,12),(22,14),(12,8),(21,5)): p.art(c*8,row*8,BERRY,{'K':K,'M':MG})
    for c,row in ((22,11),(15,9),(24,7),(12,5),(19,6)): p.art(c*8,row*8+(4 if row in (11,9,7,5) else 0),FLOWER,{'W':W,'K':K,'M':MG})
    # wall lamp
    r(80,72,12,2,K); r(80,74,12,14,MG); r(82,74,8,2,Y); r(80,88,12,1,K); r(82,89,8,2,Y)
    # the fireplace: white bricks, the mantel, the hole with the fire, the plinth
    r(0,21,64,75,W)
    for row in range(3,12):
        r(0,row*8,64,1,LG)
        for x in range(8 if row%2 else 24,64,32): r(x,row*8,2,8,LG)
    r(64,21,2,75,K)
    r(16,32,32,18,K); r(18,33,28,16,W)
    for y in range(34,48,4):
        for x in range(20,46,4): r(x,y,2,2,K)
    r(0,96,72,6,P); r(0,102,72,2,K); r(0,95,72,1,K); L.stand(12,0,9)
    r(0,104,64,80,W); r(64,104,2,80,K)
    for row in range(14,23): r(0,row*8,64,1,LG)
    r(10,124,46,60,K); 
    for x in (16,32): p.art(x,160,FLAME,{'R':R,'Y':Y,'W':LG})      # the tips red, below that yellow: one colour in a cell
    r(12,176,42,4,R); r(12,180,42,4,K)
    r(4,70,14,2,K); r(4,72,14,22,R); r(4,94,14,1,K)                       # the plant
    r(10,56,2,14,K); p.art(0,50,LEAF,{'K':K,'M':G}); p.art(12,46,LEAF,{'K':K,'M':G}); p.art(12,60,LEAF,{'K':K,'M':G})
    r(40,80,4,15,Y); r(41//2*2,76,2,4,R); r(54,84,8,11,MG); r(54,83,8,1,K)       # candle, mug
    # the sofa: a trampoline
    r(76,112,84,72,K); r(78,113,80,30,MG); r(116,114,2,28,K); r(78,114,80,1,LG)
    r(68,128,16,52,K); r(70,129,12,50,MG); r(152,128,16,52,K); r(154,129,12,50,MG)
    r(84,144,68,30,K); r(84,145,34,14,MG); r(120,145,32,14,MG); r(84,161,68,12,MG); r(84,145,32,1,LG); r(120,145,32,1,LG)
    for x in (72,160): r(x,180,4,4,K)
    r(84,176,68,8,LG); L.stand(18,10,20); L.stand(16,9,11); L.stand(16,19,21)
    # the table with the remote control, a mug and a book
    r(176,152,56,2,K); r(176,154,56,5,R); r(176,159,56,1,K); L.stand(19,22,29)
    for x in (178,224): r(x,160,6,24,K); r(x+2,160,2,24,R)
    r(196,149,16,3,K); r(198,149,2,1,R); r(204,149,2,1,Y); r(180,144,8,8,K); r(182,145,4,7,C)
    # the television with the moon, its bench
    r(236,64,68,62,K); r(238,65,64,58,MG); r(240,67,60,54,K); r(264,126,12,8,K); r(254,134,32,2,K)
    disc(p,270,94,20,20,W); disc(p,262,88,5,4,LG); disc(p,276,98,7,6,LG); disc(p,268,107,4,3,MG); disc(p,280,85,3,3,MG)
    for x,y in ((244,72),(292,76),(248,112),(290,114),(246,92)): r(x,y,2,1,W)
    r(232,136,76,48,K); r(234,137,72,3,MG); r(236,146,32,14,DG if False else MG); r(272,146,32,14,MG); r(236,164,68,16,MG); r(238,148,6,2,G); r(276,148,12,2,R); L.stand(17,29,39)
    # the curtain
    r(306,21,14,163,K)
    for x in (308,314): r(x,22,4,160,B)
    # the floor and the rug
    r(0,184,320,1,K)
    for y,o in ((191,0),(198,40)):
        r(0,y,320,1,K)
        for x in range(o,320,80): r(x,y-6,2,6,K)
    r(168,185,72,7,B); r(168,192,72,1,K)
    for x in range(168,240,8): r(x+2,187,4,3,LG if False else K)
    L.stand(23,0,40,2)
    fit(p,(R,Y,W,P,G,B,C))
    return p,L
def moon():
    BANDS=[(0,K,DG,O),(2,K,MG,LG)]
    p=Pic(BANDS,hires_rows=(0,1)); L=Level(p,18,'moon'); r=p.rect; q=random.Random(5)
    # the frame of the television
    r(0,16,320,3,MG)
    for i in range(46): r(q.randrange(0,160)*2,q.randrange(24,150),2,1,q.choice((W,W,LG,MG)))
    # the earth
    disc(p,64,62,26,26,B); 
    for x,y,rx,ry in ((54,52,10,6),(74,60,9,9),(60,76,12,5)): disc(p,x,y,rx,ry,LG)
    for y in range(36,90):
        for x in range(38,92,2):
            if p.p[y][x]!=K and ((x-54)/26)**2+((y-54)/26)**2>1.05: r(x,y,2,1,MG if p.p[y][x]==LG else K)
    # hills far away, the ground with craters
    for x in range(0,320,2):
        h=int(150-8*math.sin(x/31)-5*math.sin(x/13+1)); r(x,h,2,200-h,MG)
        r(x,h,2,1,LG)
    r(0,164,320,36,LG); r(0,164,320,1,W)
    for x,y,rx,ry in ((40,178,22,5),(120,190,30,5),(210,176,18,4),(276,190,26,5),(170,172,10,2),(300,172,12,2),(84,170,8,2)): disc(p,x,y,rx,ry,K); disc(p,x+2,y+1,rx-3,ry-1,MG)
    L.stand(21,0,40,2)
    # the lander and a flag with a bone on it
    r(244,120,40,24,K); r(246,121,36,22,Y); r(252,108,24,12,K); r(254,109,20,11,LG); r(260,112,8,5,K); r(244,130,40,1,K)
    for x,d in ((246,-1),(278,1)):
        for i in range(20): r(x+d*(i//2)//2*2,144+i,4,1,K if i%2 else LG)
        r(x+d*10-2,164,10,2,K)
    r(258,144,12,7,K); r(262,144,4,20,MG); L.stand(15,30,36)
    r(200,112,2,52,LG); r(202,112,32,20,R); p.art(206,118,[z[:12] for z in BONE],{'K':R,'Y':LG})
    fit(p,(B,Y,R,W))
    return p,L
if __name__=='__main__':
    from PIL import Image
    im=Image.new('RGB',(960,1210))
    for i,(n,f) in enumerate((('living',living),('moon',moon))):
        p,L=f(); chars,_,_,bad=p.convert(list(font.CHARS)); print(n,len(chars),'chars',len(bad),'bad cells',bad[:6]); im.paste(p.image().resize((960,600),0),(0,i*610))
    im.save('../build/livview.png')
