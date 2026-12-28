"""Level 28, the hall of the Rat King, group 16, the boss. See src/king.asm, tools/kinspr.py"""
import random,math
from newlev import *
from yard import nomice,put,fit
BG=MG; BANDS=[(0,K,DG,O),(2,BG,K,DG),(23,DG,K,LG)]; TB=BANDS[1][1:]
CROWNS=[(12,14),(25,14)]                              # the spare ones on the wall
TORCH=[(6,12),(32,12)]
def crown(q,x,y,k=Y):
    for i,z in enumerate((3,3,2,2,1,0,0,0,0,0,0)):
        for a,b in ((0,2),(10,4),(22,2)):
            if i<6: q.rect(x+a,y+i,b,1,k)
    for i in range(3): q.rect(x,y+3+i,6+i*2,1,k); q.rect(x+18-i*2,y+3+i,6+i*2,1,k); q.rect(x+8-i*2,y+3+i,8+i*4,1,k)
    q.rect(x,y+6,24,6,k); q.rect(x,y+12,24,1,K)
    for i in (2,10,18): q.rect(x+i,y+8,4,2,K)
def torch(q,f):                                      # 16 x 16: the flame
    a=random.Random(f*5+2)
    for y in range(15):
        w=(1,1,2,3,3,4,5,5,6,6,6,6,5,4,3)[y]; o=(f*2-1)*(1 if y<6 else 0)
        for x in range(8-w-w%2+o*2,8+w+w%2+o*2,2): q.rect(max(0,min(14,x)),y,2,1,Y if y>4 and abs(x-7)<w-1 or a.random()<.4 else Y)
        if 7<y<14: q.rect(6,y,4,1,W if False else BG if y>11 else Y)
def king():
    p=Pic(BANDS,hires_rows=(0,1)); L=Level(p,28,'king'); L.kind=24; r=p.rect; a=random.Random(5)
    # blocks of stone, few kinds
    for row in range(2,23):
        for c in range(40):
            if row%2==0: r(c*8,row*8,8,1,DG)
            if (c+(row//2%2)*2)%4==0: r(c*8,row*8,2,8,DG)
    # pillars
    for c in (0,37):
        x=c*8; r(x,16,24,168,K); r(x+2,16,20,168,DG); r(x+6,16,2,168,BG); r(x+14,16,2,168,BG)
    # the throne: red, gold, a round window behind
    x,y=136,112; r(x-8,y,64,72,K); r(x-6,y+1,60,70,Y); r(x,y+8,48,60,K); r(x+2,y+9,44,58,R)
    for i in range(12): 
        for j in range(3): r(x+6+j*14+(i%2)*6,y+13+i*4,2,1,K)
    r(x-8,y+44,64,2,K); r(x-6,y+46,60,8,R); r(x-8,y+54,64,2,K); r(x-6,y+56,60,2,Y)
    for q in (x-8,x+48): r(q,y-8,8,8,K); r(q+2,y-7,4,7,Y)
    r(x+16,y-7,16,8,K); r(x+18,y-6,12,7,Y); r(x+22,y-4,4,3,K)
    # a heap of cheese on either side
    def cheese(x,y,w,h):
        r(x,y,w,h,K); r(x+2,y+1,w-4,h-1,Y)
        for _ in range(w*h//90): r(x+4+a.randrange((w-12)//2)*2,y+3+a.randrange(max(1,h-6)),4,2,K)
    cheese(24,168,40,16); cheese(32,152,24,16); cheese(256,168,40,16); cheese(264,152,24,16)
    # the balcony in the middle, a shelf on each side
    def shelf(row,c0,c1):
        x,y,w=c0*8,row*8,(c1-c0)*8; r(x,y,w,8,K); r(x,y+1,w,2,R); r(x,y+4,w,3,DG); L.stand(row,c0,c1)
        for i in range(x+4,x+w-4,16): r(i,y+3,8,1,Y)
    shelf(11,10,30); shelf(17,3,11); shelf(17,29,37)
    for c in (10,29): r(c*8,96,8,8,K); r(c*8+2,96,4,7,DG)
    # banners
    for c in (13,24):
        x=c*8; r(x,24,24,40,K); r(x+2,25,20,38,R); r(x+6,33,12,2,Y); r(x+6,33,2,8,Y); r(x+16,33,2,8,Y); r(x+10,33,4,8,Y); r(x+6,41,12,3,Y)
        for i in range(6): r(x+2+i,63-i//1+0,2,1,R)
    # what helps against him: a green cloud, then stars
    x,y=152,24; r(x,y,32,40,K); r(x+2,y+1,28,38,W); 
    for cx,cy in ((8,8),(14,6),(20,9),(12,11),(18,12)): r(x+cx-2,y+cy-1,8,5,G)
    r(x+14,y+19,4,5,K); r(x+10,y+23,12,1,K); r(x+12,y+24,8,1,K); r(x+14,y+25,4,1,K)
    for i,z in enumerate(('X...X...X','XX.XXX.XX','XXXXXXXXX','XXXXXXXXX')): 
        for j,ch in enumerate(z): 
            if ch=='X': r(x+6+j*2,y+29+i,2,1,K)
    T={}; D={}
    def t(n,w,h,f): T[n]=grab(TB,w,h,f); D[n]=(w,h)
    def wall(q,c0,r0,w,h):
        for row in range(h):
            for c in range(w):
                if (row+r0)%2==0: q.rect(c*8,row*8,8,1,DG)
                if (c+c0+((row+r0)//2%2)*2)%4==0: q.rect(c*8,row*8,2,8,DG)
    for f in (0,1): t('fire%d'%f,2,2,lambda q: torch(q,f))
    for i,(c,row) in enumerate(CROWNS): t('wall%d'%i,3,2,lambda q: wall(q,c,row,3,2))
    for c,row in TORCH: x=c*8; r(x,row*8,16,16,BG); r(x+4,row*8+16,8,4,K); r(x+6,row*8+20,4,8,O if False else K); r(x+4,row*8+16,8,1,Y)
    for c,row in CROWNS: r(c*8,row*8,24,16,BG); crown(p,c*8,row*8+1); 
    fit(p,(Y,R,G,W))
    r(0,184,320,1,K); r(0,185,320,2,LG); r(0,192,320,1,K)
    for x in range(0,320,32): r(x,185,2,7,K); r(x+16,193,2,7,K)
    L.stand(23,0,40,2)
    put(L,'bone',5,16,BG); put(L,'bone',32,16,BG); put(L,'bone',9,6,BG); put(L,'sausage',28,6,BG)
    for c,row in TORCH: 
        q=Pic([(0,)+TB]); torch(q,0); [r(c*8+x,row*8+y,1,1,q.p[y][x]) for y in range(16) for x in range(16)]
    L.tiles=T; nomice(L); L.mux=146; L.write(TB,BANDS[2][1:],(40,23))
    write_tiles(L,D,B2+'king_tiles.inc')
if __name__=='__main__': king()
