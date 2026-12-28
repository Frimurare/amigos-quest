"""Level 25, the giant birch, group 13 (ref/birch.jpg, Ulf TG 20888 and 20894): a climb up the trunk, which rolls down in its own characters, and then the top of
it with the magpies' nest. See src/birch.asm, tools/birspr.py"""
import random,math
from newlev import *
import font
from yard import nomice,put,fit,edge_tile
LB=14; SKY=LB; BANDS=[(0,K,DG,O),(2,SKY,K,LG)]; TB=BANDS[1][1:]
C0,CW=12,16                                          # the trunk: first column, how many
NC=CW+4                                              # columns of characters that roll: the trunk, four with leaves
def trunk(q):                                        # 128 x 32, the same again above and below
    a=random.Random(9); q.rect(0,0,128,32,W)
    for y in range(32):
        l=int(3+1.6*math.sin(y/32*2*math.pi)+1.2*math.sin(y/32*4*math.pi+1)); e=int(3+1.8*math.sin(y/32*2*math.pi+2)+1.0*math.sin(y/32*6*math.pi))
        q.rect(0,y,l*2,1,SKY); q.rect(l*2,y,2,1,K); q.rect(128-e*2,y,e*2,1,SKY); q.rect(126-e*2,y,2,1,K)
        for x in range(126-e*2-22+(y*7%5)*2,126-e*2,2):
            if (x//2+y)%2 or x>126-e*2-10: q.rect(x,y,2,1,LG)
    for _ in range(26):                              # the black lines of the bark
        x=a.randrange(6,54)*2; y=a.randrange(32); w=a.choice((4,6,8,12,16)); q.rect(x,y,min(w,112-x),1,K)
        if w>10: q.rect(x+4,(y+1)%32,w-8,1,K)
    for x,y in ((26,6),(74,20),(50,28)):             # and its black scars
        for i,w in enumerate((2,6,10,12,10,6,2)): q.rect(x-w,(y+i)%32,w*2,1,K)
        q.rect(x-14,(y+3)%32,28,1,K)
def leaves(q):                                       # 32 x 32: thin hanging twigs with small leaves
    a=random.Random(4)
    for x in (6,22):
        for y in range(32):
            if (y*5+x)%9<6: q.rect(x+(2 if (y+x)%16>8 else 0),y,2,1,K)
        for y in range(1,32,4):
            for d in (-4,4):
                if a.random()<.72: q.rect(x+d,(y+(d>0)*2)%32,4,2,G); q.rect(x+d+(2 if d<0 else 0),(y+(d>0)*2+1)%32,2,1,G)
def chars(w,f): q=Pic([(0,)+TB]); f(q); z=snap(q,0,0,w,4); return [[z[r*w+c][0] for r in range(4)] for c in range(w)]       # by columns
def climb():
    p=Pic(BANDS,hires_rows=(0,1)); L=Level(p,25,'birch'); L.kind=21; r=p.rect
    T=chars(CW,trunk); F=chars(4,leaves); L.ring=[z for col in T+F for z in col]
    q=Pic([(0,)+TB]); GR={}
    def ga(q):                                       # the grass, two rows: its edge, and below
        a=random.Random(2); q.rect(0,4,32,12,G)
        for x in range(0,32,2): h=a.randrange(4); q.rect(x,4-h,2,h+1,G); q.rect(x,6+a.randrange(6),2,2,K)
    L.tiles={'gr0':grab(TB,4,2,ga)[:4],'gr1':grab(TB,4,2,ga)[4:]}
    L.keep(0,3); L.items.append((0,3,0,12))          # out of reach: a level must have one
    nomice(L); L.write(TB,TB,(144,23))
    b=bytearray(open(B2+'l25.bin','rb').read()); base=len(font.CHARS); b[92]=0; g=L.tnum['gr0'][0]+L.tnum['gr1'][0]     # no bubbles
    for row in range(2,25):
        for c in range(40):
            i=row*40+c; n=c-C0 if C0<=c<C0+CW else CW+c%4
            b[256+1024+1024+2048+i]=base+n*4+(row&3); b[256+i]=8|(W if n<CW else G)
            if row>=21: b[256+1024+1024+2048+i]=g[(4 if row>21 else 0)+c%4]; b[256+i]=8|G
    open(B2+'l25.bin','wb').write(b)
    write_tiles(L,{'gr0':(4,1),'gr1':(4,1)},B2+'birch_tiles.inc',f'TRUNK   = {base}\nTRC     = {C0}\nTRW     = {CW}\n')
def top():
    p=Pic(BANDS,hires_rows=(0,1)); L=Level(p,25,'birchtop'); L.file='l25b'; L.kind=21; r=p.rect; a=random.Random(5)
    # the sun, the world far below
    for y in range(-18,19): w=int(math.sqrt(18*18-y*y)*1.1)//2*2; r(268-w,62+y,2*w,1,Y)
    def house(x,y,w,wall,roof):
        h=w//4
        for i in range(h): r(x+w//2-(i+1)*2-2,y+i,(i+1)*4+4,1,roof)
        r(x,y+h,w,14,wall); r(x+6,y+h+4,6,5,K); r(x+w-12,y+h+4,6,5,K)
    for x in range(0,320,2): h=(3,4,5,6,6,6,5,4,3,2,1,1,0,1,1,2)[x//4%16]; r(x,162-h,2,60,G)
    for x in range(0,320,32): r(x+2,166,4,3,K); r(x+18,170,4,3,K)
    house(24,154,48,Y,K); house(248,154,56,W,K); house(96,158,40,R,K)
    # leaves below: the roof of the crown, soft to land on
    for c in range(40):
        a.seed(c%4)
        for row in (22,23,24): r(c*8,row*8,8,8,G)
        for i in range(4): h=(c%4*7+i*5)%6; r(c*8+i*2,176-h//2,2,h//2+1,G)
        for _ in range(9): x,y=a.randrange(4)*2,a.randrange(8 if _<4 else 24); r(c*8+x,177+y,2,1+a.randrange(2),K)
    L.stand(22,0,40,2)
    # the top of the trunk and its branches
    def bark(x0,y0,x1,y1,w0,w1):
        n=int(max(abs(x1-x0)/2,abs(y1-y0)))
        for i in range(n+1):
            x=x0+(x1-x0)*i/n; y=y0+(y1-y0)*i/n; w=int(w0+(w1-w0)*i/n)//2*2; x=int(x-w/2)//2*2
            r(x,int(y),w,1,W); r(x,int(y),2,1,K); r(x+w-2,int(y),2,1,K)
            if i%7==3: r(x+2,int(y),w//2,1,K)
    bark(160,184,158,64,24,8)
    def branch(c0,c1,row,root):
        x,w=c0*8,(c1-c0)*8; r(x,row*8,w,1,K); r(x,row*8+1,w,3,W); r(x,row*8+4,w,1,K)
        for i in range(x+6,x+w,14): r(i,row*8+1,4,2,K)
        L.stand(row,c0,c1)
        for i in range(c0,c1):                       # hanging twigs
            n=(i*7+row)%4
            if n==3: continue
            for y in range(6+n*3): r(i*8+2+(y%4>1)*2,row*8+5+y,2,1,K)
            for y in range(3,6+n*3,4): r(i*8+((y//4)%2)*4,row*8+5+y,4,2,G)
    for a_ in ((160,168,124,150),(158,160,190,142),(158,128,124,110),(158,112,184,94),(158,92,98,68)): bark(*a_,8,6)
    B=[(5,16,18),(23,35,17),(7,18,13),(22,34,11),(3,13,8)]
    for b in B: branch(*b,20)
    # the nest: twigs, and what the magpies have taken
    x,y=136,56
    for i in range(12): w=48-abs(i-3)*2-(i>6)*(i-6)*4; r(160-w//2//2*2,y+i,w//2*2,1,O if False else K)
    for i in range(30): u,v=a.randrange(138,178)//2*2,y+a.randrange(10); r(u,v,4,1,LG)
    L.stand(7,17,23)
    fit(p,(G,W,Y,R))
    put(L,'bone',6,7,SKY); put(L,'bone',30,10,SKY); put(L,'bone',9,12,SKY); put(L,'bone',19,6,SKY); put(L,'sausage',31,16,SKY)
    nomice(L); L.write(TB,TB,(60,22))
climb(); top()
