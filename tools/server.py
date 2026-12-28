"""Level 24, the server corner, group 12: inside the rack (ref/server-rack.jpg, Ulf TG 20886). Two fans, three machines, loose plugs. See src/server.asm, tools/srvspr.py"""
from newlev import *
from yard import nomice,put,fit
BG=LG; BANDS=[(0,K,DG,O),(2,BG,K,MG),(23,MG,K,O)]; TB=BANDS[1][1:]
UNITS=[(7,12,28),(14,3,26),(19,12,27)]               # top row, columns: B, C, A
SOCKET=[(20,5),(22,12),(23,17)]; HOME=[(26,22),(13,6),(14,13)]; COL=[Y,P,R]      # the socket and the loose plug of each
FANS=[(5,4,14),(29,4,23)]                            # column, wind from row to row
def face(q,col,happy):
    q.rect(0,0,24,16,K); q.rect(2,1,20,14,K)
    for x in (6,16): q.rect(x,4,2,3,col)
    if happy: q.rect(6,10,2,1,col); q.rect(16,10,2,1,col); q.rect(8,11,8,2,col)
    else: q.rect(8,10,8,1,col); q.rect(6,11,4,2,col); q.rect(14,11,4,2,col)
def swirl(q,f):                                      # the blue displays of the photo
    q.rect(0,0,24,16,B)
    for i in range(14): q.rect(((i*7+f*5)%11)*2+0,(i*5+f*3)%14+1,2,1,K)
    q.rect(0,0,24,1,K); q.rect(0,15,24,1,K); q.rect(0,0,2,16,K); q.rect(22,0,2,16,K)
def sock(q,col,f):                                   # 0 quiet, 1 and 2 it crackles, 3 the plug is in
    q.rect(0,0,16,16,BG)
    q.rect(0,4,16,12,K); q.rect(2,5,12,10,MG if f<3 else MG); q.rect(4,7,8,6,K); q.rect(2,5,12,1,col); q.rect(2,14,12,1,col)
    if f==0: q.rect(6,9,4,2,MG)
    if f in (1,2):
        z=[(2,0),(4,1),(6,2),(4,3),(6,4),(8,5),(6,6),(8,7),(6,9),(8,10)]
        for x,y in z: q.rect(x if f==1 else 14-x,y,2,1,col)
        for x,y in ((10,1),(12,2),(10,3)): q.rect(x if f==1 else 14-x,y,2,1,col)
    if f==3: q.rect(4,7,8,6,col); q.rect(6,1,4,6,col); q.rect(4,0,4,2,col); q.rect(4,9,8,1,K)
PLUG=["........","KKKKKKK.","KccKcccK","KKKKcccK","KccKcccK","KKKKKKK."]
def server():
    p=Pic(BANDS,hires_rows=(0,1)); L=Level(p,24,'server'); r=p.rect; L.kind=20
    def cable(pts,col,w=2):
        for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
            n=int(max(abs(x1-x0)/2,abs(y1-y0),1))
            for i in range(n+1): r(int(x0+(x1-x0)*i/n)//2*2,int(y0+(y1-y0)*i/n),w,2,col)
    def arc(x0,y0,x1,y1,sag,col): cable([(x0+(x1-x0)*i/12,y0+(y1-y0)*i/12+sag*(1-((i-6)/6)**2)) for i in range(13)],col)
    # the back of the cabinet, the roof with its holes, the rails
    r(0,16,320,3,W); r(0,19,320,1,K)
    for y in (22,26): 
        for x in range(100,220,8): r(x+(y==26)*4,y,2,2,MG)
    for c in (0,38):
        r(c*8,20,16,164,W); r(c*8+(14 if c==0 else 0),20,2,164,K)
        for y in range(24,184,8): r(c*8+4,y+2,6,4,K)
    r(24,60,2,120,MG); r(300,24,2,160,MG)
    # black cables behind, as on the photo
    arc(100,76,150,150,30,K); arc(120,76,100,184,-6,K); arc(170,72,228,112,20,K); arc(176,76,196,150,-14,K); arc(110,130,190,130,22,K); arc(290,60,250,20,10,K) if False else None
    arc(96,130,116,170,8,K); arc(210,120,224,180,10,K); arc(130,20,150,56,-8,K)
    # the loose cables
    arc(196,76,226,176,24,Y); arc(108,24,108,48,-4,P); arc(120,60,114,104,14,R)
    # the thermometer
    r(286,76,18,28,K); r(288,77,14,26,W); r(290,81,10,12,K); r(292,83,2,3,W); r(292,87,2,3,W); r(296,83,2,7,W); r(290,96,10,1,LG)
    # the machines
    for k,(row,c0,c1) in enumerate(UNITS):
        x,y,w=c0*8,row*8,(c1-c0)*8
        r(x,y,w,16,K); r(x+2,y+1,w-4,14,MG); r(x+2,y+1,w-4,1,W); r(x+2,y+13,w-4,1,LG)
        r(x+40,y+4,32,2,K)
        for i in range(4,(w-32)//8-1):               # ports
            if x+32+i*8<x+w-12: r(x+34+i*8,y+7,6,5,K); r(x+36+i*8,y+7,2,1,LG)
        L.stand(row,c0,c1)
    # the power strip with its red switch
    r(16,168,72,16,K); r(18,169,68,3,DG if False else MG); L.stand(21,2,11)
    for x in (48,64): r(x,173,12,8,MG); r(x+2,175,2,3,K); r(x+8,175,2,3,K)
    r(80,174,4,3,G); 
    # the white box
    r(280,144,24,40,K); r(282,145,20,38,W); r(282,145,20,1,LG); L.stand(18,34,38)
    for y in (152,156,160): r(284,y,2,2,G)
    r(290,170,8,1,LG)
    # the wind of the fans
    WIND=[[W if (x,y) in a else BG for x in (0,2,4,6) for _ in (0,1)] for a in () for y in range(8)]
    wa=lambda q: [q.rect(x,y,2,3,W) for x,y in ((2,0),(6,4))]; wb=lambda q: [q.rect(x,y,2,2,W) for x,y in ((0,3),(4,6))]
    T={}; D={}
    def t(n,w,h,f): T[n]=grab(TB,w,h,f); D[n]=(w,h)
    t('wa',1,1,wa); t('wb',1,1,wb)
    for c0,r0,r1 in FANS:
        for row in range(r0,r1):
            for c in range(c0,c0+6):
                if (c+row)%2==0: r(c*8,row*8,8,8,BG); (r(c*8+2,row*8,2,3,W),r(c*8+6,row*8+4,2,3,W))
                elif (c+row*2)%3==0: r(c*8,row*8,8,8,BG); (r(c*8,row*8+3,2,2,W),r(c*8+4,row*8+6,2,2,W))
    def fan(q,f):                                    # seen from below: frame, ring, blades
        q.rect(0,0,48,16,K)
        import math
        for y in range(1,15):
            for x in range(0,24):
                dx,dy=(x-11.5)/11,(y-7.5)/6.8; d=dx*dx+dy*dy
                if d<1:
                    a=(math.atan2(dy,dx)/math.pi*2.5+f*.5)%1
                    q.rect(x*2,y,2,1,MG if d>.06 and a<.55 else K)
                if .82<d<1 or .3<d<.4: q.rect(x*2,y,2,1,LG)
    for f in (0,1): t('fan%d'%f,6,2,lambda q: fan(q,f))
    for c0,_,_ in FANS: p.rect(c0*8,16,48,16,K); q=Pic([(0,)+TB]); fan(q,0); [p.rect(c0*8+x,16+y,1,1,q.p[y][x]) for y in range(16) for x in range(48)]
    # displays, sockets, plugs, the switch
    for k in range(3):
        t('sad%d'%k,3,2,lambda q: face(q,COL[k],0)); t('ok%d'%k,3,2,lambda q: face(q,COL[k],1))
        for f in range(4): t('so%d%d'%(k,f),2,2,lambda q: sock(q,COL[k],f))
        t('pl%d'%k,2,1,lambda q: q.art(0,1,PLUG,{'K':K,'c':COL[k]}))
    for f in (0,1): t('sw%d'%f,3,2,lambda q: swirl(q,f))
    t('dark',3,2,lambda q: (q.rect(0,0,24,16,K),q.rect(16,3,4,1,MG)))
    t('swon',3,1,lambda q: (q.rect(2,2,20,6,K),q.rect(4,3,16,5,R),q.rect(4,3,8,2,Y if False else R),q.rect(10,3,2,3,K)))
    t('swoff',3,1,lambda q: (q.rect(2,5,20,3,K),q.rect(4,6,16,2,MG)))
    t('wall1',2,1,lambda q: None)
    def stamp(cells,c,row,w):
        for i,(b,k) in enumerate(cells):
            for y in range(8):
                for x in range(4 if k>=8 else 8):
                    v=(b[y]>>(6-2*x)&3) if k>=8 else (b[y]>>(7-x)&1); col={0:BG,1:K,2:MG,3:k&7}[v] if k>=8 else (k if v else BG)
                    r((c+i%w)*8+x*(2 if k>=8 else 1),(row+i//w)*8+y,2 if k>=8 else 1,1,col)
    fit(p,(R,Y,P,C,W,G,B))
    for k,((row,c0,c1),(sc,sr),(hc,hr)) in enumerate(zip(UNITS,SOCKET,HOME)): stamp(T['sad%d'%k],c0+1,row,3); stamp(T['so%d0'%k],sc,sr,2); stamp(T['pl%d'%k],hc,hr,2)
    stamp(T['swon'],4,20,3)
    # the floor: the edge of the cabinet, the wooden panel under it
    r(0,184,320,16,O); r(0,184,320,1,K); r(0,185,320,3,MG); r(0,188,320,1,K)
    for x in range(12,320,40): r(x,189,2,11,K)
    L.stand(23,0,40,2)
    put(L,'bone',7,8,BG); put(L,'bone',31,6,BG); put(L,'bone',16,22,BG); put(L,'bone',24,5,BG); put(L,'sausage',35,17,BG)
    L.tiles=T; nomice(L); L.mux=168; L.write(TB,BANDS[2][1:],(192,23))
    U=UNITS; by=lambda n,v: n.ljust(8)+'!byte '+','.join(map(str,v))+'\n'
    write_tiles(L,D,B2+'srv_tiles.inc',by('u_row',[u[0] for u in U])+by('u_col',[u[1]+1 for u in U])+by('so_c',[s[0] for s in SOCKET])+by('so_r',[s[1] for s in SOCKET])+by('ho_c',[s[0] for s in HOME])+by('ho_r',[s[1] for s in HOME])+by('pl_col',COL)+by('wa_b',T['wa'][0][0])+by('wb_b',T['wb'][0][0]))
if __name__=='__main__': server()
