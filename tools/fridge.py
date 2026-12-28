"""Level 26, the refrigerator, group 14: icy shelves, eggs that roll, mould that wakes up in the dark, a tin of herring that swells. See src/fridge.asm, tools/frispr.py"""
import random
from newlev import *
from yard import nomice,put,fit
LB=14; BG=C; BANDS=[(0,K,DG,O),(2,BG,K,LB),(23,W,K,LB)]; TB=BANDS[1][1:]
TIN=(31,21)                                          # the tin of herring: column, row
def tin(q,f):                                        # 32 x 16: flat, swollen, about to burst, open
    top=(4,2,0,5)[f]; q.rect(0,0,32,16,BG)
    for y in range(top,16):
        d=0 if f in (0,3) else min(4,max(0,4-abs(y-9)//2)) if f==2 else (2 if 5<y<13 else 0)
        q.rect(4-d//2*2,y,24+d//2*4,1,K); q.rect(6-d//2*2,y,20+d//2*4,1,Y)
    if f: 
        if f<3: q.rect(8,top,16,1,K); q.rect(6,top+1,20,1,Y)
    if f==3: q.rect(4,5,24,3,K); q.rect(8,6,16,1,LB)
    q.rect(4,15,24,1,K); q.rect(8,9,16,4,K); q.rect(10,10,8,2,Y); q.rect(20,10,2,2,Y) ; q.rect(18,11,2,1,Y)      # a fish
    if f<3: q.rect(4-(f==2)*2,top,2,1,BG); q.rect(26+(f==2)*2,top,2,1,BG)
def lamp(q,on):
    q.rect(0,0,40,2,K); q.rect(4,2,32,9,K); q.rect(6,2,28,8,Y if on else LB); q.rect(10,3,6,2,W if False else BG); q.rect(8,11,24,1,K)
    if on:
        for x in (4,12,20,28,34): q.rect(x,13,2,2,Y)
def fridge():
    p=Pic(BANDS,hires_rows=(0,1)); L=Level(p,26,'fridge'); L.kind=22; r=p.rect; a=random.Random(3)
    # walls
    for x in (0,304): r(x,16,16,168,W)
    r(14,16,2,168,K); r(304,16,2,168,K); r(16,16,288,2,W); 
    for y in range(28,180,24): r(4,y,6,2,LB); r(310,y,6,2,LB)
    def shelf(row,c0,c1):
        x,y,w=c0*8,row*8,(c1-c0)*8; r(x,y,w,1,K); r(x,y+1,w,3,W); r(x,y+4,w,2,LB); r(x,y+6,w,1,K); L.stand(row,c0,c1)
        for i in range(x+4,x+w-6,24): r(i,y+2,8,1,LB)
    shelf(8,2,29); shelf(13,9,38); shelf(18,2,28)
    for c in (5,9,10,14,19,24,27):                   # icicles
        h=4+c*7%9; r(c*8+2,71,4,h//2,W); r(c*8+2,71+h//2,2,h//2+1,W)
    for c in (13,21,30,36): h=3+c%5; r(c*8,111,4,h//2+1,W); r(c*8,111+h//2,2,h//2,W)
    # top shelf: the eggs in their tray, the milk
    r(16,54,40,10,K); r(18,56,36,7,LB)
    for x in (18,30,42): r(x,48,8,8,K); r(x+2,49,4,7,W)
    x=184; r(x,40,24,24,K); r(x+2,41,20,22,W); r(x+2,50,20,5,LB)
    r(x+4,30,16,3,K); r(x+6,31,12,1,W)
    for i in range(7): r(x+4-i//2//2*2,33+i,16+i//2//2*4,1,K); r(x+6-i//2//2*2,33+i,12+i//2//2*4,1,W)
    r(x+10,34,2,6,LB); r(x,40,24,1,K)
    for ox,rows in ((3,('X...X','XX.XX','X.X.X','X...X')),): 
        for j,z in enumerate(rows):
            for i,c in enumerate(z):
                if c=='X': r(x+6+i*2,57+j,2,1,K)
    # the shelf in the middle: cheese, pickles, ketchup
    for i in range(16): r(100+i*0,88+i,min(8+i*3,44),1,K); r(102,88+i,max(0,min(4+i*3,40)),1,Y)
    r(100,103,44,1,K)
    for x,y in ((106,96),(118,98),(128,101)): r(x,y,4,2,K)
    r(168,82,20,22,K); r(170,84,16,19,G); r(168,80,20,4,K); r(170,81,16,2,W)
    for x,y in ((172,88),(178,90),(174,95),(180,97)): r(x,y,2,5,K)
    r(272,80,14,24,K); r(274,82,10,21,R); r(276,72,6,9,K); r(278,73,2,8,W); r(274,90,10,6,LB)
    # the lowest shelf: butter, a bowl of yoghurt
    r(72,134,40,10,K); r(74,135,36,6,Y); r(70,141,44,3,K); r(72,142,40,1,LB)
    r(176,130,28,14,K); r(178,132,24,8,P); r(182,140,16,3,P); r(180,128,20,3,K); r(182,129,16,2,W)
    # the drawers under it
    for x in (18,122):
        r(x,151,100,33,K); r(x+2,152,96,31,W); r(x+2,152,96,3,LB); r(x+34,158,32,5,K); r(x+36,159,28,3,LB)
        for i in range(8,92,12): r(x+i,168,6,14,LB)
    r(16,183,288,1,K)
    T={}; D={}
    def t(n,w,h,f): T[n]=grab(TB,w,h,f); D[n]=(w,h)
    for f in range(4): t('tin%d'%f,4,2,lambda q: tin(q,f))
    def jet(q,f):
        a.seed(f+7); q.rect(0,0,16,8,W)
        for y in range(8):
            q.rect(0 if (y+f*3)%4 else 2,y,2,1,LB); q.rect(14 if (y+f*3+2)%4 else 12,y,2,1,LB)
            q.rect(4+a.randrange(4)*2,y,2,1,LB if a.random()<.6 else W)
    for f in (0,1): t('jet%d'%f,2,1,lambda q: jet(q,f))
    t('nojet',2,1,lambda q: None)
    t('lamp0',5,2,lambda q: lamp(q,0)); t('lamp1',5,2,lambda q: lamp(q,1))
    fit(p,(W,Y,G,R,P))
    q=Pic([(0,)+TB]); tin(q,0); [r(TIN[0]*8+x,TIN[1]*8+y,1,1,q.p[y][x]) for y in range(16) for x in range(32)]; L.stand(TIN[1],TIN[0],TIN[0]+4)
    q=Pic([(0,)+TB]); lamp(q,1); [r(112+x,18-2+y,1,1,q.p[y][x]) for y in range(16) for x in range(40)]
    # the bottom of it
    r(0,184,320,1,K); r(0,188,320,1,LB); r(0,193,320,7,LB); r(0,192,320,1,K)
    L.stand(23,0,40,2)
    put(L,'bone',17,7,BG); put(L,'bone',34,4,BG); put(L,'sausage',27,12,BG); put(L,'bone',4,17,BG); put(L,'bone',28,22,BG)
    fit(p,(Y,W,R,G,P))
    L.tiles=T; nomice(L); L.mux=162; L.write(TB,BANDS[2][1:],(60,23))
    write_tiles(L,D,B2+'frid_tiles.inc',f'TINC    = {TIN[0]}\nTINR    = {TIN[1]}\n')
if __name__=='__main__': fridge()
