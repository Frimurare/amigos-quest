"""The living room once more, late in the evening, group 11: level 23, the robot vacuum cleaner (Ulf TG 20884). The same furniture as tools/living.py, blue in
the dark. See src/robot.asm and tools/robspr.py."""
from c64pic import Pic
from level import *
from yard import nomice,put,fit
from bed import snap
from living import LEAF,FLAME,BUD,TVC,TVR
B2='../build/'
LB=14; WALL,SH=B,LB                                 # the wall, what is lit by the lamp and the television
SOCK=[".KKKKK..",".KWWWK..",".KSSSK..",".KWWWK..",".KSSSK..",".KWWWK..",".KWWWK..",".KWWWK..",".KWWWK..",".KWWWKK.",".KSWWWWK","KSSWWWSS","KSSWWWSS","KSSWWWSS",".KSWWWSK","..KKKKK."]     # 8 double pixels wide
SOCKS=[(6,11),(14,9),(24,12),(35,7)]                # column, the lower of its two rows
FACE={                                              # what the robot thinks: 24 x 40 double pixels on the television, five rows of cells
 'fz':(G,[(4,16,6,2),(14,16,6,2),(8,28,8,2)]),                                           # asleep
 'fn':(G,[(5,10,4,8),(15,10,4,8),(5,26,2,2),(7,28,10,2),(17,26,2,2)]),                      # cleans, happy
 'fa':(R,[(3,8,3,2),(5,10,3,2),(7,12,3,2),(18,8,3,2),(16,10,3,2),(14,12,3,2),(4,14,5,5),(15,14,5,5),(4,28,16,2),(4,30,2,3),(18,30,2,3)]),     # has seen him
 'fx':(Y,[(4+i,10+i*2,2,2) for i in range(5)]+[(8-i,10+i*2,2,2) for i in range(5)]+[(14+i,10+i*2,2,2) for i in range(5)]+[(18-i,10+i*2,2,2) for i in range(5)]+[(9,26,6,8)])}      # chokes
ROBO=["....RRRR....","..KKKKKKKK..".replace('K','S'),".SSSSSSSSSS.","SSSSSSSSSSSS","SWWSSSSSSWWS",".SS......SS."]
def robot():
    BANDS=[(0,K,DG,O),(2,WALL,K,SH),(23,BR,K,O)]
    p=Pic(BANDS,hires_rows=(0,1)); L=Level(p,23,'robot'); r=p.rect; L.kind=19; L.extra=None
    r(0,16,320,4,SH); r(0,20,320,1,K)
    # the lamp rail, lit now
    r(228,21,4,5,K); r(208,26,48,2,K)
    for x in (208,228,248): r(x,28,4,3,K); r(x-2,31,8,4,Y); r(x-2,35,8,1,W)
    for x in (208,228,248):
        for i,y in enumerate(range(37,48,2)):
            for u in range(x-4-i//2*2+(i%2)*2,x+8+i//2*2,8): r(u,y,2,1,Y)
    # the painted tree, its flowers are shut for the night
    def line(x0,y0,x1,y1,w):
        n=int(max(abs(x1-x0)/2,abs(y1-y0)))
        for i in range(n+1): x=x0+(x1-x0)*i/n; y=y0+(y1-y0)*i/n; r(int(x)//2*2,int(y),w,max(1,w//3),K)
    pts=[(156,120),(154,110),(160,98),(158,86),(152,74),(156,62),(164,52),(160,42),(164,34)]
    for i,(u,v) in enumerate(zip(pts,pts[1:])): line(*u,*v,(12,12,10,10,8,8,8,6)[i])
    for a in ((160,110,180,106),(160,86,124,82),(160,60,180,57)): line(*a,6)
    def branch(c0,c1,row): r(c0*8,row*8,(c1-c0)*8,3,K); r(c0*8+4,row*8+3,(c1-c0)*8-8,1,SH); L.stand(row,c0,c1)
    branch(21,27,13); branch(9,16,10); branch(21,27,7)
    for c,row in ((21,12),(12,9),(22,6),(18,5)): p.art(c*8,row*8,LEAF,{'K':K,'M':SH})
    for c,row in ((17,8),(11,6)): p.art(c*8,row*8,BUD,{'K':K,'M':SH})
    # the fireplace: bricks in the dark, the last of the fire
    for row in range(3,23):
        r(0,row*8,64,1,P)
        for x in range(8 if row%2 else 24,64,32): r(x,row*8,2,8,P)
    r(64,21,2,163,K)
    r(24,32,24,16,K); r(26,33,20,14,SH)
    for y in range(35,46,4): r(28,y,16,2,K)
    r(0,96,72,6,P); r(0,102,72,2,K); r(0,95,72,1,K); L.stand(12,0,9)
    r(8,120,48,64,K)
    for x in (16,32): p.art(x,160,FLAME,{'R':R,'Y':Y,'W':Y})
    r(16,176,32,4,R)
    r(0,80,16,15,K); r(2,80,12,14,R); r(0,80,16,2,K); r(6,64,2,16,K); p.art(0,56,LEAF,{'K':K,'M':G}); p.art(8,64,LEAF,{'K':K,'M':G})
    # the sofa: still a trampoline
    r(80,112,80,72,K); r(82,113,76,30,SH); r(118,114,2,28,K)
    for x in (72,152): r(x,128,16,56,K); r(x+2,129,12,50,SH)
    r(88,144,64,1,K); r(88,145,30,14,SH); r(120,145,32,14,SH); r(88,160,64,16,SH)
    r(88,177,64,7,K); L.stand(18,11,19); L.stand(16,9,11); L.stand(16,19,21)
    # the table
    r(176,152,56,2,K); r(176,154,56,5,R); r(176,159,56,1,K); L.stand(19,22,29)
    for x in (176,224): r(x,160,8,24,K); r(x+2,160,4,24,R)
    # the television, its bench
    r(232,64,64,60,K); r(234,65,60,57,SH); r(238,70,52,52,K)
    T={}; q=Pic([(0,K,B,LB)])
    for n,(col,rs) in FACE.items():
        q.rect(0,0,48,40,K)
        for x,y,w,h in rs: q.rect(x*2,y,w*2,h,col)
        T[n]=[z for row in range(5) for z in tvsnap(q,row,6)]
    q.rect(0,0,48,40,K); q.art(16,0,SOCK,{'K':K,'W':W,'S':W})     # the hint: a sock on its way down to the robot
    for y in range(18,24): q.rect(22,y,4,1,Y) if y<21 else q.rect(20+(y-21)*2-0,y,8-(y-21)*4,1,Y) if y<23 else None
    q.art(12,26,[z for z in ROBO for _ in (0,1)],{'R':G,'S':G,'W':G}); T['fh']=[z for row in range(5) for z in tvsnap(q,row,6)]
    q.rect(0,0,48,40,K); q.art(0,0,["........",".Y....Y.","YYY..YYY",".YYYYYY.",".YYYYYY.","YYY..YYY",".Y....Y.","........"],{'Y':Y}); T['fb']=tvsnap(q,0,2)
    for i in range(5):
        for c in range(6): stamp(p,T['fz'][i*6+c],TVC+c,TVR+i)
    r(258,124,12,8,K); r(248,132,32,4,K)
    r(232,136,72,48,K); r(234,137,68,3,SH); r(236,146,30,14,SH); r(270,146,30,14,SH); r(236,164,64,16,SH); r(240,150,8,2,G); r(280,150,8,2,R); L.stand(17,29,38); L.stand(8,29,37)
    # the curtain
    r(304,21,16,163,K)
    for x in (306,312): r(x,22,4,161,P)
    # the dock of the robot
    r(310,160,10,24,K); r(312,162,6,18,W); r(314,166,2,3,R)
    # the floor and the rug
    r(0,184,320,1,K)
    for y,o in ((191,0),(198,40)):
        r(0,y,320,1,K)
        for x in range(o,320,80): r(x,y-6,2,6,K)
    r(168,185,72,7,P); r(168,192,72,1,K)
    for x in range(168,240,8): r(x+2,187,4,3,K)
    L.stand(23,0,40,2)
    fit(p,(R,Y,W,P,G,C))
    put(L,'bone',3,11,WALL); put(L,'bone',10,4,WALL); put(L,'bone',22,4,WALL); put(L,'bone',31,7,WALL); put(L,'sausage',25,18,WALL)
    # the socks: cells behind and in front
    for c,row in SOCKS: r(c*8,row*8-8,16,16,WALL)
    T['wall']=[(bytes(8),1)]
    z=Pic([(0,WALL,K,SH)]); z.art(0,0,SOCK,{'K':K,'W':W,'S':SH}); T['so']=[v for row in (0,1) for v in snap(z,0,row,2,1)]
    for n,a in (('fia',FLAME),('fib',[z[::-1] for z in FLAME])): z.rect(0,0,16,16,K); z.art(0,0,a,{'R':R,'Y':Y,'W':Y}); T[n]=[v for row in (0,1) for v in snap(z,0,row,2,1)]
    L.tiles=T; nomice(L); L.mux=204; L.write(BANDS[1][1:],BANDS[2][1:],(110,18))
    o='; made by tools/robot.py\n'
    for n,(a,b) in L.tnum.items():
        for lab,v in ((n+'_c',a),(n+'_k',b)):
            if n in ('fia','fib','wall') and lab.endswith('_k'): continue
            for i in range(0,len(v),18): o+=(lab if i==0 else '').ljust(8)+'!byte '+','.join(map(str,v[i:i+18]))+'\n'
    o+='sk_col  !byte '+','.join(str(c) for c,_ in SOCKS)+'\nsk_row  !byte '+','.join(str(w) for _,w in SOCKS)+'\n'
    open(B2+'rob_tiles.inc','w').write(o)
def tvsnap(q,row,n):                                # cells of the screen: the ground is the wall colour, so black is a colour of its own (01)
    o=[]
    for c in range(n):
        px=[q.p[row*8+y][c*8:c*8+8] for y in range(8)]; f=({v for z in px for v in z}-{K}) or {G}; assert len(f)==1,(row,c,f); f=f.pop()
        o.append((bytes(sum((3 if z[i*2]==f else 1)<<(6-2*i) for i in range(4)) for z in px),8|f))
    return o
def stamp(p,cell,c,row):
    b,k=cell
    for y in range(8):
        for i in range(4): p.rect(c*8+i*2,row*8+y,2,1,{0:WALL,1:K,2:SH,3:k&7}[b[y]>>(6-2*i)&3])
if __name__=='__main__': robot()
