"""Level 27, the food cellar, group 15 (ref/food-cellar.jpg, Ulf TG 20892): pine shelves with home-made beer and wine; no names on the labels. See src/food.asm, tools/foospr.py"""
import random
from newlev import *
from yard import nomice,put,fit
BG=LG; BANDS=[(0,K,DG,O),(2,BG,K,O),(23,DG,K,LG)]; TB=BANDS[1][1:]
ROWA,ROWB=17,10
LIFT=[(10,ROWA),(27,ROWA)]; CHAMP=(18,ROWB); LYING=(33,ROWA); GHOST=(4,ROWB)      # the bottles that do something: column, the shelf they stand on
def bottle(q,x,y,glass,label,cap,shift=0,mark=None):  # 16 x 32
    r=lambda a,b,w,h,c: q.rect(x+a+shift,y+b,w,h,c)
    r(6,0,6,4,K) if cap is not None else None
    if cap is not None: r(6,1,4,3,cap); r(4,1,2,3,K); r(10,1,2,3,K); r(6,0,4,1,K); r(4,0,2,1,BG); r(10,0,2,1,BG)
    r(4,4,8,5,K); r(6,4,4,5,glass)
    for i,w in enumerate((8,12,16)): r(8-w//2,9+i,w,1,K); r(10-w//2,9+i,w-4,1,glass) if i else None
    r(0,12,16,20,K); r(2,12,12,19,glass); 
    r(2,16,12,8,label); r(2,16,12,1,K); r(2,23,12,1,K)
    if mark=='ghost': r(6,18,4,4,W); r(6,19,2,1,K); r(4,21,8,1,W)
    elif mark=='star': r(6,18,4,3,K)
    elif mark: r(4,19,8,1,K); r(4,21,6,1,K)
def food():
    p=Pic(BANDS,hires_rows=(0,1)); L=Level(p,27,'food'); L.kind=23; r=p.rect; a=random.Random(8)
    for x,y in ((40,28),(120,34),(212,26),(280,36),(66,100),(172,96),(250,100),(100,164),(48,160)): r(x,y,8,1,O if False else K); r(x+6,y+1,6,1,K)       # cracks in the plaster
    # the ceiling, the rack
    r(0,16,320,5,O); r(0,21,320,1,K)
    for x in range(20,320,64): r(x,18,30,1,K)
    for c in (1,37): r(c*8,22,8,162,K); r(c*8+2,22,4,162,O)
    def shelf(row,c0,c1):
        x,y,w=c0*8,row*8,(c1-c0)*8; r(x,y,w,8,K); r(x,y+1,w,6,O)
        for i in range(x+6,x+w-10,40): r(i,y+4,16,1,K)
        L.stand(row,c0,c1)
    for z in ((2,10),(12,27),(29,37)): shelf(ROWB,*z)
    shelf(ROWA,2,37)
    B_=lambda c,row,*k,**m: bottle(p,c*8,row*8-32,*k,**m)
    B_(2,ROWB,O,Y,R,mark='x'); B_(4,ROWB,O,B,B,mark='ghost')
    B_(12,ROWB,O,C,W,mark='x'); B_(14,ROWB,O,C,W,mark='x'); B_(16,ROWB,O,C,W,mark='x'); B_(20,ROWB,R,BG,K,mark='x'); B_(24,ROWB,P,BG,K,mark='x')
    B_(30,ROWB,O,G,W,mark='star'); B_(35,ROWB,O,G,W,mark='star')
    for c in (2,4,6): B_(c,ROWA,O,Y,Y,mark='star')
    for c in (14,16,18): B_(c,ROWA,O,R,R,mark='x')
    for c in (22,24): B_(c,ROWA,G,BG,K,mark='star')
    # the drawers, jam
    x,y=184,152; r(x,y,104,32,K); r(x+2,y+1,100,4,O); r(x+2,y+6,100,11,O); r(x+2,y+18,100,13,O); L.stand(19,23,36)
    for yy in (y+10,y+23): r(x+8,yy,30,1,K); r(x+60,yy+3,34,1,K); r(x+46,yy,12,3,K)
    for c,k in ((3,R),(5,Y),(7,R)):
        x=c*8; r(x,164,16,20,K); r(x+2,165,12,3,k); r(x+2,170,12,13,k); r(x+2,175,12,4,BG)
    T={}; D={}
    def t(n,w,h,f): T[n]=grab(TB,w,h,f); D[n]=(w,h)
    KIND={'li':(O,P,Y,'star'),'ch':(G,BG,O,'star')}
    for n,(g,l,cap,m) in KIND.items():
        t(n+'0',2,4,lambda q: bottle(q,0,0,g,l,cap,0,m)); t(n+'1',2,1,lambda q: bottle(q,2,0,g,l,cap,0,m)); t(n+'2',2,1,lambda q: bottle(q,-2,0,g,l,cap,0,m)); t(n+'3',2,1,lambda q: bottle(q,0,0,g,l,None,0,m))      # still, shakes, open
    def lying(q,cap):                                # 32 x 16, its mouth to the left
        for i in range(32):
            h=4 if i<10 else 8 if i<14 else 12 if i<16 else 14
            q.rect(i//2*2,9-h//2,2,h,K)
            if h>4: q.rect(i//2*2,10-h//2,2,h-2,G)
        q.rect(4,8,8,2,G); q.rect(30,2,2,14,K); q.rect(18,4,8,10,BG); q.rect(18,4,2,10,K); q.rect(24,4,2,10,K)
        if cap: q.rect(0,7,4,4,K); q.rect(0,8,4,2,O)
        else: q.rect(0,7,4,4,BG); q.rect(4,7,2,4,K)
    t('ly0',4,2,lambda q: lying(q,1)); t('ly1',4,2,lambda q: lying(q,0))
    def foam(q,h):                                   # 16 x 8, h lines of it
        a.seed(3)
        for y in range(8-h,8):
            q.rect(0 if y%4 else 2,y,2,1,W); q.rect(2,y,12,1,W); q.rect(14 if (y+2)%4 else 12,y,2,1,W)
            if h==8 or y>8-h+1: q.rect(2+a.randrange(6)*2,y,2,1,O if a.random()<.5 else BG)
    for i in range(4): t('fo%d'%i,2,1,lambda q: foam(q,2+2*i))
    t('body',2,1,lambda q: foam(q,8)); t('none',2,1,lambda q: None)
    fit(p,(R,Y,C,P,G,B,W))
    def stamp(n,c,row):
        w,h=D[n]
        for i,(b,k) in enumerate(T[n]):
            for y in range(8):
                for x in range(8):
                    v=(b[y]>>(6-2*(x//2))&3) if k>=8 else (b[y]>>(7-x)&1); r((c+i%w)*8+x,(row+i//w)*8+y,1,1,{0:BG,1:K,2:O,3:k&7}[v] if k>=8 else (k if v else BG))
    for c,row in LIFT: stamp('li0',c,row-4)
    stamp('ch0',CHAMP[0],CHAMP[1]-4); stamp('ly0',LYING[0],LYING[1]-2)
    # the floor: old stone
    r(0,184,320,1,K); r(0,185,320,2,LG); r(0,192,320,1,K)
    for x in range(0,320,40): r(x,185,2,7,K); r(x+20,193,2,7,K)
    L.stand(23,0,40,2)
    put(L,'bone',7,9,BG); put(L,'bone',32,9,BG); put(L,'bone',22,5,BG); put(L,'bone',14,22,BG); put(L,'sausage',30,16,BG)
    L.mouse(120,23,72,158); L.mouse(150,ROWB,100,186)
    L.tiles=T; L.mux=142; L.slots=[8,2,0,0]; L.write(TB,BANDS[2][1:],(20,23))
    write_tiles(L,D,B2+'food_tiles.inc')
if __name__=='__main__': food()
