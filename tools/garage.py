"""Levels 4 and 5: Ulf's garage has two doors, one level each. Left door: white Tesla Model 3. Right door: black Mercedes W177.
No badges and no number plates on the cars."""
import math,random
from c64pic import Pic
from level import *
BANDS=[(0,K,DG,O),(2,LG,DG,O),(23,MG,DG,LG)]
class Garage:
    def __init__(s,n,name,seed):
        s.p=Pic(BANDS,hires_rows=(0,1)); s.L=Level(s.p,n,name); s.r=s.p.rect; s.q=random.Random(seed); s.room()
    def tile(s,cells,make,kinds):                     # a few different cells, spread at random
        t=[make() for _ in range(kinds)]
        for c,row in cells:
            for x,y,w,k in s.q.choice(t): s.r(c*8+x,row*8+y,w,1,k)
    def room(s):
        r,q=s.r,s.q
        r(0,16,320,24,O)                              # chipboard ceiling
        s.tile([(c,row) for c in range(40) for row in(2,3,4)],lambda:[(q.randrange(3)*2,q.randrange(8),q.choice((2,4)),q.choice((Y,Y,Y,DG))) for _ in range(6)],12)
        r(0,38,320,2,DG)
        r(0,184,320,1,DG)
        s.tile([(c,row) for c in range(40) for row in(23,24)],lambda:[(q.randrange(4)*2,q.randrange(1,8),2,q.choice((DG,LG,LG))) for _ in range(q.choice((1,2,3,4)))],9)
    def door(s,c0,c1,whiteto=999):                    # roller door with white edges on the panels, not behind a black car
        s.d=(c0,c1,whiteto); x,w=c0*8,(c1-c0)*8
        for y in range(56,184,24): s.r(x,y,w,1,DG); s.r(x,y+1,w if y<120 else min(w,whiteto-x),2,W)
        for a in (x,x+w-8):
            s.r(a,40,2,144,DG); s.r(a+6,40,2,144,DG)
            for y in range(44,184,8): s.r(a+2,y,4,1,DG)
    def lamp(s,c0,c1):
        x,w=c0*8,(c1-c0)*8; s.r(x,24,w,8,W); s.r(x,24,w,1,DG); s.r(x,31,w,1,DG); s.r(x,24,2,8,DG); s.r(x+w-2,24,2,8,DG)
    def shelf(s,row,c0,c1,brackets=()):
        x,y,w=c0*8,row*8,(c1-c0)*8
        s.r(x,y,w,1,DG); s.r(x,y+1,w,2,Y); s.r(x,y+3,w,3,O); s.r(x,y+6,w,1,DG); s.r(x,y,2,7,DG); s.r(x+w-2,y,2,7,DG); s.L.stand(row,c0,c1)
        for c in brackets: s.r(c*8+2,y+8,4,7,O); s.r(c*8,y+8,2,8,DG); s.r(c*8+6,y+8,2,4,DG); s.r(c*8+2,y+15,2,1,DG)
    def tin(s,c,row,k,w=1,h=1):                       # paint tin or box standing on the shelf below
        x,y=c*8,row*8; s.r(x,y,w*8,h*8,DG); s.r(x+2,y+1,w*8-4,h*8-2,k); s.r(x+2,y+3,w*8-4,1,DG)
    def disc(s,cx,cy,ry,c,ri=0,y0=0,y1=199):
        for y in range(max(y0,cy-ry),min(y1+1,cy+ry)):
            for x in range((cx-ry-2)//2*2,cx+ry+2,2):
                d=math.hypot(x+1-cx,y+.5-cy)
                if ri<=d<ry: s.r(x,y,2,1,c)
    def wheel(s,cx,cy,R,spokes):
        s.disc(cx,cy,R+3,DG,y1=cy-2); s.disc(cx,cy,R,DG); s.disc(cx,cy,R-4,LG)
        for a in range(0,360,360//spokes):
            for d in range(2,R-3): s.r(int((cx+math.cos(math.radians(a+18))*d)//2*2),int(cy+math.sin(math.radians(a+18))*d),2,1,DG)
        s.disc(cx,cy,2,DG)
    def car(s,x0,top,glass,pillars,body,line,glasscol,glint,wheels,length,mirror=False,extras=()):
        X=lambda x:(x0+(length-2-x if mirror else x))//2*2
        def at(pts,x):
            for (a,b),(c,d) in zip(pts,pts[1:]):
                if a<=x<=c: return b+(d-b)*(x-a)/max(1,c-a)
            return None
        for x in range(0,length,2):
            y=round(at(top,x)); s.r(X(x),y,2,172-y,body); s.r(X(x),y,2,2 if abs(at(top,min(x+2,length-2))-y)<2 else 3,line)
        s.r(X(length-2 if mirror else 0),154,2,16,line); s.r(X(0 if mirror else length-2),154,2,16,line)
        s.r(x0,170,length,1,line); s.r(x0+6,171,length-12,4,DG)
        for x in range(glass[0][0],glass[-1][0]+1,2):
            y=round(at(glass,x)); s.r(X(x),y,2,max(1,146-y),glasscol)
            if glint is not None and (x//2)%9==4: 
                for k in range(y+3,143): s.r(X(min(glass[-1][0],x+(143-k)//2*2)),k,2,1,glint) if y<k and round(at(glass,min(glass[-1][0],x+(143-k)//2*2)))<k else None
        for a,w in pillars: s.r(min(X(a),X(a+w-2)),126,w,20,body) if False else [s.r(X(a+i),round(at(glass,a+i)),2,146-round(at(glass,a+i)),body) for i in range(0,w,2)]
        for kind,x,y,w,h,c in extras: s.r(min(X(x),X(x+w-2)),y,w,h,c)
        for cx,R,n in wheels: s.wheel(X(cx),184-R,R,n)
    def opens(s,c0,c1,lever,meat):            # call last: remembers which cells show only door, and what is outside
        door=Garage.__new__(Garage); door.p=Pic(BANDS,hires_rows=(0,1)); door.r=door.p.rect; Garage.door(door,*s.d)
        cell=lambda p,c,r:[p.p[r*8+y][c*8:c*8+8] for y in range(8)]
        for row in range(5,23):
            for c in range(c0+1,c1-1):
                if cell(s.p,c,row)==cell(door.p,c,row): assert s.L.attr[row*40+c]==0; s.L.attr[row*40+c]=128
        p=Pic(BANDS,hires_rows=(0,1)); r=p.rect; q=random.Random(5)          # two columns, 18 rows of winter
        r(0,40,16,144,LG)
        for y in range(40,120,8):
            for x in (0,8): r(x+q.randrange(4)*2,y+q.randrange(8),2,1,W)      # it snows
        for x,h in enumerate((0,3,7,12,16,11,6,2)): r(x*2,136-h,2,h,G)       # spruces
        r(0,136,16,8,G)
        for x,h in enumerate((1,2,2,3,4,4,3,2)): r(x*2,136+h,2,1,DG); r(x*2,137+h,2,7-h,LG)
        r(0,144,16,40,W)
        for y in range(144,184,8): r(q.randrange(8)*2,y+q.randrange(8),2,1,LG)
        rows=[]
        for row in range(5,23):
            a,b=p.cell(0,row),p.cell(1,row); assert a and b,row; a=(a[0],a[1]); k=a[1] if any(a[0]) else b[1]; rows.append((a[0],b[0],k if k&8 else 8|1))
        lc,lr=lever; X,Y0=lc*8,lr*8; r=s.r
        def draw(down):
            r(X,Y0,16,16,LG); r(X+2,Y0+4,12,8,DG); r(X+4,Y0+5,8,6,O)
            r(X+6,Y0+(3 if not down else 7),4,6,DG); r(X+4,Y0+(0 if not down else 12),8,4,DG); r(X+6,Y0+(0 if not down else 12),4,4,R)
            r(X+6,Y0+(10 if not down else 5),4,1,R)                       # a red dot, so that all four cells are red in both positions
        grab=lambda:[s.p.cell(lc+i,lr+j)[0] for j in(0,1) for i in(0,1)]
        draw(1); pulled=grab(); draw(0); assert grab()
        mc,mr=meat; b=Pic(BANDS,hires_rows=(0,1)); b.rect(0,0,320,200,W); b.art(mc*8,mr*8,BALL,{'K':DG,'O':O,'Y':W})
        s.L.guest=2; s.L.mux=150; s.L.slots=[2,10,8,0]; s.L.guests=[(-24,163,0,296,0)]
        s.L.door=(rows,(pulled,lever,(lc*4+4,lr*8+8)),([b.cell(mc+i,mr)[0] for i in(0,1)],meat,(mc*4+4,mr*8+4)))
    def finish(s,start=(18,23)): s.L.stand(23,0,40,2); s.L.write(BANDS[1][1:],BANDS[2][1:],start)

# ---------------------------------------------------------------- level 3, left door
g=Garage(4,'tesla',3); g.lamp(5,13); g.lamp(24,32); g.door(1,29)
top=[(0,158),(4,154),(14,151),(46,147),(56,144),(82,131),(100,128),(116,128),(136,132),(158,142),(172,146),(176,152)]
glass=[(62,143),(84,134),(100,131),(116,131),(134,135),(148,142)]
g.car(56,top,glass,[(102,4)],W,DG,DG,LG,[(34,14,5),(140,14,5)],176,extras=[
    ('lamp',2,155,14,1,DG),('lamp',4,156,12,2,LG),('lamp',4,158,8,1,DG),('rear',166,150,10,4,O),('door',60,147,2,22,DG),('door',104,147,2,22,DG),('door',144,147,2,12,DG),
    ('grip',92,151,8,1,DG),('grip',134,151,8,1,DG),('mirror',64,142,6,4,W),('mirror',64,146,6,1,DG)])
g.L.stand(16,19,23); g.L.stand(19,8,14); g.L.stand(18,26,29)
g.shelf(11,2,14,(4,11)); g.shelf(11,27,40,(30,37)); g.shelf(6,31,40)
g.tin(39,10,Y); g.tin(37,10,R); g.tin(34,5,Y,2); g.tin(38,5,B,2)
# fire extinguisher and tyres on the right wall
for y in (152,168): g.r(288,y,32,16,DG); g.r(290,y+3,28,1,LG); g.r(290,y+12,28,1,LG); g.r(288,y,2,2,LG); g.r(318,y,2,2,LG); g.r(288,y+14,2,2,LG); g.r(318,y+14,2,2,LG)
g.r(288,151,32,1,DG); g.L.stand(19,36,40)
g.r(264,112,16,24,DG); g.r(266,116,12,18,R); g.r(268,112,8,3,DG); g.r(264,112,4,4,LG); g.r(276,112,4,4,LG); g.r(268,122,8,5,LG)
g.L.bone(3,9,DG); g.L.bone(31,9,DG); g.L.bone(36,17,DG); g.L.ball(32,4,DG) if False else g.L.ball(20,9,DG)
g.L.mouse(250,11,216,294); g.L.mouse(200,23,100,290); g.finish()

# ---------------------------------------------------------------- level 4, right door
g=Garage(5,'mercedes',4); g.lamp(3,11); g.lamp(19,27); g.door(1,17,88)
g.shelf(11,18,40,(22,30)); g.shelf(6,28,40,())
top=[(0,157),(4,152),(18,149),(50,146),(78,131),(98,128),(134,129),(150,134),(160,146),(166,152)]
glass=[(60,143),(82,133),(98,131),(132,132),(146,137),(152,143)]
g.car(96,top,glass,[(100,4),(134,4)],DG,K,K,None,[(32,14,5),(134,14,5)],168,mirror=True,extras=[
    ('lamp',2,153,16,4,LG),('rear',156,148,10,5,O),('crease',22,155,126,1,LG),('crease',50,148,100,1,LG),('door',60,150,2,18,K),('door',102,150,2,18,K),('door',140,150,2,10,K),
    ('grip',90,151,8,1,LG),('grip',130,151,8,1,LG),('sill',50,166,70,1,LG)])
g.L.stand(16,16,21); g.L.stand(19,26,31); 
# stack of tyres by the door, bucket on top
for y in (136,152,168): g.r(16,y,40,16,DG); g.r(18,y+3,36,1,LG); g.r(18,y+12,36,1,LG); g.r(16,y,2,2,LG); g.r(54,y,2,2,LG); g.r(16,y+14,2,2,LG); g.r(54,y+14,2,2,LG)
g.L.stand(17,2,7)
# orange overalls on a hook under the shelf
def overalls(x):
    r=g.r; r(x+10,95,2,6,DG)
    r(x+6,99,10,3,O); r(x+2,102,18,5,O); r(x,105,22,20,O); r(x+4,125,14,28,O)
    r(x+4,107,2,18,DG); r(x+16,107,2,18,DG); r(x,125,4,1,DG); r(x+18,125,4,1,DG); r(x+10,102,2,20,DG); r(x+10,130,2,23,DG); r(x+4,124,14,1,Y); r(x+4,143,14,1,Y); r(x+4,153,14,1,DG)
overalls(288)
# bow saw on the wall
for x in range(0,48,2): y=58+int((abs(x-23)/23)**3*8); g.r(248+x,y,2,3,Y); g.r(248+x,y+3,2,1,DG)
g.r(248,66,2,6,Y); g.r(294,66,2,6,Y); g.r(248,71,48,1,DG)
g.tin(19,10,R); g.tin(20,10,Y,2); g.tin(29,10,Y); g.tin(33,10,B,2); g.tin(39,10,R); g.tin(29,5,O,2); g.tin(33,5,R); g.tin(38,5,Y,2)
g.L.bone(3,15,DG); g.L.bone(24,9,DG); g.L.bone(35,4,DG) if False else g.L.bone(30,4+0,DG) if False else g.L.bone(36,9,DG); g.L.ball(20,14,DG)
g.L.mouse(230,11,150,290); g.L.mouse(180,23,90,290); g.opens(1,17,(33,16),(8,22)); g.finish()
