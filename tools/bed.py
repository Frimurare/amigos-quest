"""The bedroom, group 7: level 17 and the bonus room in the painting. See src/bed.asm and tools/bedspr.py. By night: blue wall, light blue doors; when the
lamp is lit the program changes the two colours of the picture."""
import math,random
from c64pic import Pic
from level import *
from yard import nomice,thing,put,GEMA,fit,crown,oval,T_IN
LB=14
UP=[20+4*i for i in range(5)]; LOW=[24,28,32]       # doors of the wardrobe: columns
SHELFU,SHELFL=9,13                                  # rows Amigo stands on in there
B0=10; BN=10                                        # the duvet: first column, columns
BASE=[2,3,4,4,3,2,3,4,4,3,2]                        # its height at the edges of the columns, times four lines above line 144
WSTEP=4
def bump(d): return 4 if d<4 else 3 if d<10 else 2 if d<14 else 1 if d<19 else 0        # the wave, by the distance to its crest
def snap(p,c0,r0,w,h,force=None):
    o=[]
    for r in range(r0,r0+h):
        for c in range(c0,c0+w):
            z=p.cell(c,r); assert z,('colours',c,r,sorted({v for j in range(8) for v in p.p[r*8+j][c*8:c*8+8]}))
            o.append((z[0],force if force and z[1]>=8 or not any(z[0]) and force else z[1]))
    return o
def door(p,c,r0,h,state,low=False):                 # 0 shut, 1 ajar, 2 open
    x,y=c*8,r0*8; r=p.rect; H=h*8; r(x,y,32,H,B)
    if state<2:
        w=30 if state==0 else 22
        r(x,y,32,H,K); r(x+32-w,y+1,w-2,H-2,LB)
        r(x+32-w,y+1,2,H-3,W) if False else None
        k=y+H-10 if not low else y+44
        r(x+32-w+2,k,4,4,W); r(x+32-w+2,k+3,4,1,K)
        if state==1: r(x+2,y+1,6,H-2,B)
    else:
        r(x,y,8,H,K); r(x+2,y+1,4,H-2,LB)           # the door seen from the edge
        r(x+8,y,24,2,K); r(x+30,y,2,H,K); r(x+8,y+H-1,24,1,K)
        if not low:
            for i,(cc,hh) in enumerate(((R,14),(W,14),(P,14))): r(x+8+i*8,y+2,6,hh,cc); r(x+8+i*8,y+2+hh,6,1,K); r(x+14+i*8,y+2,2,hh-2,K) if i<2 else None
        else:
            r(x+8,y+3,22,1,K)
            r(x+10,y+4,4,12,Y); r(x+18,y+4,4,12,W); r(x+10,y+16,4,1,K); r(x+18,y+16,4,1,K)
            s=(SHELFL-r0)*8; r(x+8,y+s,24,4,LB); r(x+8,y+s+4,24,1,K)
            for i,(cc,hh) in enumerate(((G,42),(R,50),(P,42))): r(x+8+i*8,y+s+8,6,hh,cc); r(x+8+i*8,y+s+8+hh,6,1,K)
            r(x+8,y+H-8,14,6,K); r(x+10,y+H-6,10,4,LB)
def duvet(p,c,vl,vr):                               # one column, rows 14-17: the sheet above, the duvet below
    x=c*8; p.rect(x,112,8,32,LB); low=max(int(144.5-4*(vl+(vr-vl)*(i+1)/8)) for i in range(0,8,2))+1     # plain cloth in the cells of the edge: fewer characters
    for i in range(0,8,2):
        t=144-4*(vl+(vr-vl)*(i+1)/8); t=int(t+.5)
        for y in range(max(112,t),144):
            u=(i//2,y%8); d=y-t
            p.rect(x+i,y,2,1,K if d<2 else LB if y//8>low//8 and u in ((1,1),(0,2),(2,2),(1,3),(3,5),(2,6),(0,6),(3,7)) else P)
def bedroom():
    BANDS=[(0,K,DG,O),(2,B,K,LB),(23,BR,K,O)]
    p=Pic(BANDS,hires_rows=(0,1)); L=Level(p,17,'bedroom'); r=p.rect; L.kind=11
    r(0,16,320,4,LB); r(0,20,320,1,K)
    # how much noise he has made
    for i,ch in enumerate('NOISE'):
        g=font.glyph(ch)
        for y in range(8):
            for x in range(8):
                if g[y]>>(7-x)&1: p.p[24+y][(20+i)*8+x]=W
    # the window by night, the curtain, the sill and the radiator
    r(0,26,36,102,K); r(0,28,32,98,W); r(0,31,14,92,B); r(18,31,12,92,B)
    for x,y in ((4,36),(20,44),(20,60),(20,92)): r(x,y,2,1,W)
    for y in range(-8,9):
        for x in range(-8,9,2):
            if x*x+y*y<=64 and (x-4)**2+(y+2)**2>44: r(8+x if 8+x<14 else 12,50+y,2,1,Y)
    r(32,22,16,82,K); r(34,23,12,80,P)
    for y in range(24,104,8): r(36,y+1,2,5,K); r(42,y,2,3,K); r(42,y+6,2,2,K)
    r(28,21,24,2,K)
    r(0,128,50,4,LB); r(0,132,50,1,K); r(48,128,2,5,K); L.stand(16,0,6)
    r(0,104,48,23,K); r(0,127,48,1,K)               # the weather station with its clock
    for i in range(5): r(i*8,112,8,8,B)
    for x,c in ((2,Y),(16,G),(26,C)): r(x,106,8 if c==Y else 6,4,c)
    for x,c in ((2,G),(16,Y),(26,C)): r(x,121,8 if x==2 else 6,4,c)
    r(0,140,48,40,K)
    for x in range(0,48,8): r(x+2,142,4,36,LB)
    # the bed, seen from its foot: buttoned headboard, two pillows with a tuft of hair each, the duvet, four feet, the frame
    r(80,84,80,28,K); r(82,86,76,26,LB)
    for y in range(88,96):
        for k in range(82,158,2):
            if (k//2+y)%8==0 or (k//2-y)%8==0: r(k,y,2,1,K)
    H1=["...K..K...",".KKKKKK.K.","KKKKKKKKK.","KKKKKKKKKK","KKKKKKKKKK","KKKKKKKKKK","KKKKKKKKKK",".KKKKKKKK."]
    H2=["...K..K...",".KKLKKKLK.","KKLKKLKKLK","KLKKLKKLKK","KLKKLKLKLK","KLKLKKLKLK","KKLKLKKLKK",".KKKKKKKK."]
    for x,h in ((84,H1),(124,H2)):
        r(x+2,99,28,1,K); r(x,100,32,12,K); r(x+2,100,28,12,W); p.art(x+6,103,h,{'K':K,'L':LB})
    for c in range(B0,B0+BN): duvet(p,c,BASE[c-B0],BASE[c-B0+1])
    r(80,112,2,50,K); r(158,112,2,50,K)
    r(80,144,80,18,K)
    FOOT=[".....KK.",".KKKKWWK","KWKWKWWK","KWKWKWWK","KWWWWWWK","KWWWWWWK",".KWWWWWK",".KWWWWK.",".KWWWWK.","..KWWWK.","..KWLWK.","..KWWWK.","..KWWWK.","...KKK.."]
    r(82,144,76,1,K); r(82,145,76,15,B)
    for i,x in enumerate((88,104,120,136)): p.art(x,146,[z[::-1] for z in FOOT] if i%2 else FOOT,{'K':K,'W':W,'L':LB})
    r(80,160,80,6,K); r(82,161,76,3,R)
    for x in (80,152): r(x,164,8,20,K); r(x+2,164,4,19,R)
    # the bedside table with a pair of round glasses
    r(56,136,24,48,K); r(56,136,24,3,LB); [(r(58,y,20,14,R),r(66,y+5,4,2,K)) for y in (145,161)]; r(58,140,20,4,R); L.stand(17,7,10)
    for x in (58,68): r(x+2,130,4,1,K); r(x,131,2,4,K); r(x+6,131,2,4,K); r(x+2,135,4,1,K)
    r(66,132,2,1,K)
    # the painting: a river, huts, high trees
    def painting():
        r(64,32,72,48,K); r(66,33,68,46,R); r(70,37,60,38,K); r(72,40,56,32,G)
        for row in (5,6):
            for c in range(9,16): p.art(c*8,row*8,[z[(c%2)*4:(c%2)*4+4] for z in T_IN],{'G':G,'K':K})
        r(72,56,56,8,G); r(72,64,56,8,B); r(72,63,56,1,K)
        for c in range(9,16): r(c*8+(c%2)*4,66+c%2*3,4,1,LB)
        for x in (80,96): r(x,54,8,2,K); r(x-2,56,12,2,LB); r(x,58,8,5,K); r(x+2,59,2,2,Y)
        r(112,58,8,1,Y); r(114,59,4,3,K); r(108,62,16,2,K)
        r(128,40,2,32,K); r(70,40,2,32,K); r(72,72,56,3,K); r(70,75,60,1,K)
    painting()
    # the brass lamp
    r(148,74,8,9,K); r(150,75,4,7,Y); r(152,66,2,8,K); r(150,62,2,5,K); r(148,61,2,3,K)
    for i in range(6): r(144-i*2,62+i,6+i*2 if i<5 else 14,1,Y if i else K)
    r(136,68,14,1,K)
    # the wardrobe
    def closed():
        for c in UP: door(p,c,4,5,0)
        for c in UP: door(p,c,9,14,0,True)
    T={}
    for n,cs,r0,h,low in (('up',UP,4,5,False),('low',LOW,9,14,True)):
        for st in (0,1,2):
            door(p,cs[0],r0,h,st,low); T[f'{n}{st}']=snap(p,cs[0],r0,4,h)
    closed()
    # feet that stick out, the clothes stand with the red cap, the chest of drawers
    r(160,184-1,160,1,K)
    x=168; r(x+4,112,2,70,K); r(x-6,116,22,2,K); r(x-4,182,18,2,K)
    r(x,107,12,5,K); r(x+2,106,8,5,R); r(x+10,110,6,2,R)
    r(x-6,118,8,34,K); r(x+6,118,10,26,K); r(x+8,118,6,24,W)
    r(288,144,32,40,K); r(288,144,32,3,LB)
    for y in (152,168): r(290,y,28,14,B); r(300,y+5,8,2,Y)
    r(290,148,28,3,B)
    L.stand(18,36,40)
    # floor boards, two of them loose, and the rug
    r(0,184,320,1,K)
    for y,o in ((191,0),(198,40)):
        r(0,y,320,1,K)
        for x in range(o,320,80): r(x,y-6,2,6,K)
    for x in (168,272): r(x,185,16,6,O); r(x,184,16,1,K); r(x+2,187,2,2,K); r(x+12,187,2,2,K); r(x-2 if x>2 else x,185,2,7,K)
    r(192,185,72,8,R); r(192,186,72,1,K) if False else None
    for x in (192,260): r(x,185,4,8,R)
    for x in range(200,256,8): r(x+2,188,4,2,K)
    r(192,193,72,1,K)
    L.stand(23,0,40,2)
    for c in range(26,38): r(c*8,24,8,7,Y); r(c*8,24,8,1,K); r(c*8+6,24,2,7,K); r(c*8,30,8,1,K)
    fit(p,(W,R,Y,P,G))
    L.bone(17,5); L.bone(12,21); put(L,'bone',1,9,B)
    put(L,'sausage',36,17,LB)
    L.ring=[]
    # the moving parts
    q=Pic(BANDS); real=set()
    for wx in range(0,132,WSTEP):
        h=[min(8,b+bump(abs(8*i+24-wx))) for i,b in enumerate(BASE)]; real|={(u,v-u) for u,v in zip(h,h[1:])}
    assert all(-3<=d<=3 for _,d in real); print('duvet shapes',len(real))
    for vl in range(9):
        for d in range(-3,4):
            if (vl,d) not in real: d=min((e for u,e in real if u==vl),key=lambda e:abs(e-d),default=0)
            vr=min(8,max(0,vl+d)); duvet(q,0,vl,vr)
            for i in range(4): T.setdefault(f'duv{i}',[]).append(snap(q,0,14+i,1,1,12)[0])
    q.rect(0,64,32,8,B); q.art(8,64,BONE,{'K':K,'Y':Y}); T['bone']=snap(q,1,8,3,1)
    T['colon']=[(bytes([0,0,0x18,0x18,0,0x18,0x18,0]),5)]
    L.tiles=T; nomice(L); L.write(BANDS[1][1:],BANDS[2][1:],(216,23))
    o='; made by tools/bed.py\n'
    for n,(a,b) in L.tnum.items():
        for lab,v in ((n+'_c',a),(n+'_k',b)):
            if n.startswith('duv') and lab.endswith('_k'): continue
            for i in range(0,len(v),20): o+=(lab if i==0 else '').ljust(8)+'!byte '+','.join(map(str,v[i:i+20]))+'\n'
    o+='w_bump  !byte '+','.join(str(bump(d)) for d in range(20))+'\n'
    o+='duv_b   !byte '+','.join(map(str,BASE))+'\n'
    open('../build/bed_tiles.inc','w').write(o)
def river():
    BANDS=[(0,K,DG,O),(2,LB,K,G),(19,B,K,LB)]
    p=Pic(BANDS,hires_rows=(0,1)); L=Level(p,17,'river'); L.file='l17b'; r=p.rect; L.kind=12; L.extra=dict(things=[],thin=[]); L.split=50+19*8-1
    q=random.Random(3)
    r(0,16,320,4,R); r(0,20,320,1,K)
    for c,row in ((2,14),(13,13),(29,13),(37,11)): r(c*8,row*8,8,136-row*8+16,G); r(c*8,row*8,2,152-row*8,K); r(c*8+6,row*8,2,152-row*8,K)
    for cx,cy,rx,ry in ((18,58,40,34),(72,84,30,20),(110,54,36,26),(172,42,34,18),(236,56,42,32),(204,84,20,16),(296,96,28,16)):
        for y in range(max(21,cy-ry),cy+ry):
            for x in range(max(0,cx-rx)//2*2,min(320,cx+rx),2):
                d=((x+1-cx)/rx)**2+((y+.5-cy)/ry)**2
                if d<1: r(x,y,2,1,K if d>.88 or (T_IN[y%8][x//2%8]=='K') else G)
    for c in range(40): p.art(c*8,16*8,[z[(c%2)*4:(c%2)*4+4] for z in T_IN],{'G':G,'K':K}); r(c*8+(c%3)*2,126+c%3-1,4,2,G)
    # huts on poles, landing stages
    for x in (0,):
        r(x,104,56,2,K); r(x+4,98,44,6,K); r(x+12,92,28,6,K); r(x+20,88,12,4,K); r(x+6,99,40,3,W); r(x+14,94,24,3,W)
        r(x+4,106,44,30,K); r(x+6,107,40,28,LB); r(x+18,114,12,21,K)
    def stage(c0,c1,row): r(c0*8,row*8,(c1-c0)*8,4,W); r(c0*8,row*8+4,(c1-c0)*8,2,K); L.stand(row,c0,c1); [r(x,row*8+6,4,152-row*8-6,K) for x in range(c0*8+4,c1*8,24)]
    stage(0,8,17); stage(34,40,17)
    def branch(c0,c1,row): r(c0*8,row*8,(c1-c0)*8,8,LB); r(c0*8,row*8,(c1-c0)*8,3,W); r(c0*8,row*8+3,(c1-c0)*8,2,K); L.stand(row,c0,c1)
    branch(11,16,12); branch(18,23,9); branch(26,31,12)
    # the water
    r(0,152,320,1,K)
    for i in range(70): c,row,k=q.randrange(40),q.randrange(19,25),q.randrange(4); r(c*8+(0,2,4,0)[k],row*8+(4,6,3,7)[k],(4,6,4,8)[k],1,LB)
    for c in (15,23):
        r(c*8,152,24,8,B); r(c*8,152,24,5,G); r(c*8,152,24,1,K); r(c*8+2,157,20,1,K); r(c*8+10,153,2,3,K); L.stand(19,c,c+3)
    # the man who fishes
    x=280; r(x,170,40,8,K); r(x+2,171,36,3,R); r(x+18,156,8,14,K); r(x+20,161,4,8,W); r(x+14,155,16,2,Y); r(x+18,153,8,2,Y); r(x+6,160,12,1,K); r(x-2,158,8,1,K); r(x-2,158,2,22,W)
    for row in range(3,8):
        for c in range(36,39): r(c*8,row*8,8,7,R); r(c*8,row*8+7,8,1,K)
    fit(p,(R,W,Y,G))
    for i,(c,row) in enumerate(((2,15),(6,15),(12,10),(14,10),(19,7),(21,7),(27,10),(29,10),(35,15),(37,15),(16,16),(24,16),(11,15),(29,15))):
        thing(L,c,row,[z.replace('K','.') for z in GEMA],{'c':B if i in (4,5,8,9) else R,'W':LB},LB)
    nomice(L); L.write(BANDS[1][1:],BANDS[2][1:],(10,17))
if __name__=='__main__': bedroom(); river()
