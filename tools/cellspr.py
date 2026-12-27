"""Sprites of the basement group: house spiders, the laundry basket, the lifters of the drum, the hand of the sauna dial, the foot, drops.
They take the place of the crab and the big rat ($6400, frames 144-179) while these levels are in memory, see src/cellar.asm."""
import math
from sprites import *
from sprites import wide as dbl
N0=144; NMAX=36; FR=[]; NAMES={}
def add(name,frames): NAMES[name]=N0+len(FR); FR.extend([list(f) for f in frames])
one=lambda rows: multi(norm(dbl(rows)))+[0]
hi=lambda rows: black(norm(rows))+[0]
def line(g,pts):
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
        n=max(abs(x1-x0),abs(y1-y0),1)
        for k in range(int(n*2)+1): x=round(x0+(x1-x0)*k/n/2); y=round(y0+(y1-y0)*k/n/2); g[max(0,min(20,y))][max(0,min(23,x))]='#'
def blob(g,cx,cy,rx,ry):
    for y in range(21):
        for x in range(24):
            if ((x-cx)/rx)**2+((y-cy)/ry)**2<=1: g[y][x]='#'
def spider(f):                                      # seen from above, head down, hanging on its thread: eight long bent legs
    g=[['.']*24 for _ in range(21)]
    blob(g,11.5,7,3.6,4.4); blob(g,11.5,13.2,2.6,2.6)
    for s in (-1,1):
        X=lambda d:11.5+s*d
        for (a,b,c),(ya,yb,yc) in (((2,7,9+f),(11,5,0)),((2,8,11),(12,9,5+2*f)),((2,8,11-f),(13,13,17+f)),((2,6,7-f),(14,17,20))): line(g,[(X(a),ya),(X(b),yb),(X(c),yc)])
    g[14][10]='.'; g[14][13]='.'
    return [''.join(r) for r in g]
def runner(f):                                      # seen from the side: knees above the body
    g=[['.']*24 for _ in range(21)]
    blob(g,8,13.5,4.6,3.6); blob(g,14.5,14.5,3,2.4)
    for i,(hip,knee,foot) in enumerate(((10,4,0),(11,8,5),(14,16,19),(15,20,23))):
        d=(1 if (i+f)%2 else -1); line(g,[(hip,14),(knee+d*.5,6+(i in (1,2))),(foot+d*1.5 if 0<foot<23 else foot+(d if foot==0 and d>0 else d if foot==23 and d<0 else 0),20)])
    g[14][16]='.'
    return [''.join(r) for r in g]
def curled():
    g=[['.']*24 for _ in range(21)]
    blob(g,11.5,16,4.6,3.6)
    for s in (-1,1):
        for a,b,c in ((2,6,1),(3,8,3),(3,9,6)): line(g,[(11.5+s*a,14),(11.5+s*b,10),(11.5+s*c,7)])
    return [''.join(r) for r in g]
add('SPHANG',[hi(spider(0)),hi(spider(1))]); add('SPRUN',[hi(runner(0)),hi(runner(1)),hi(flip(runner(0))),hi(flip(runner(1)))]); add('SPDEAD',[hi(curled())])
BASKET=["............"]*7+["...ww.pp....","..wwwwppww..",".pwwwppwwwp.","gggggggggggg","gggggggggggg",".g.gg.gg.gg.",".g.gg.gg.gg.",".gggggggggg.",".g.gg.gg.gg.",".g.gg.gg.gg.",".gggggggggg.","..g.g.gg.g..","..g.g.gg.g..","..gggggggg.."]
add('BASKET',[one(BASKET)])
add('LIFTER',[one(["wwwwwwwwwwww","wggggggggggg","gggggggggggg",".gggggggggg.","..gggggggg..","...gggggg...","....gggg...."]+["............"]*14)])
def hand(k):                                        # sixteen places from lower left over the top to lower right
    g=[['.']*24 for _ in range(21)]; a=math.radians(-130+260*k/15); cx,cy=11.5,10
    for i in range(0,22):
        d=i/2-2; x=cx+d*math.sin(a); y=cy-d*math.cos(a)
        for ox in ((0,1) if d<6 else (0,)): 
            if 0<=round(y)<21 and 0<=round(x)+ox<24: g[round(y)][round(x)+ox]='#'
    blob(g,cx,cy,2.2,2.2); return [''.join(r) for r in g]
add('HAND',[hi(hand(k)) for k in range(16)])
def skin(rows): return [''.join({'g':'p','p':'g'}.get(c,c) for c in r) for r in rows]        # pink, the own colour is black
def lined(rows):                                    # a black line round it, double pixels
    o=[list(r) for r in rows]
    for y in range(21):
        for x in range(12):
            if rows[y][x]=='.' and any(0<=y+b<21 and 0<=x+a<12 and rows[y+b][x+a]!='.' for a,b in ((0,1),(0,-1),(1,0),(-1,0))): o[y][x]='p'
    return [''.join(r) for r in o]
LEG=["............"]*7+["gggggggggggg"]*8+["............"]*6
FOOT=["............",".....ggg....","....ggggg...","....gwwgg...",".....gggggg.",".....gggggg.","......ggggg.","gggggggggg..","gggggggggg..","gggggggggg..","gggggggggg..","gggggggggggg","gggggggggggg","gggggggggggg","ggggggggggg."]+["............"]*6
FOOT2=["............","..ggg.......","..gggg......","..gwwgggg...","...gggggggg.",".....gggggg.","......ggggg.","gggggggggg..","gggggggggg..","gggggggggg..","gggggggggg..","gggggggggggg","gggggggggggg","gggggggggggg","ggggggggggg."]+["............"]*6
LEG,FOOT,FOOT2=(skin([''.join(z) for z in lined(q)]) for q in (LEG,FOOT,FOOT2))
add('LEG',[one(LEG)]); add('FOOT',[one(FOOT),one(FOOT2)])
def drops(f):
    g=[['.']*24 for _ in range(21)]
    for i,(x,y) in enumerate(((3,3),(9,9),(15,1),(20,7),(6,14),(17,13),(12,5))):
        y=(y+f*6+i)%19; g[y][x]=g[y+1][x]='#'; g[y+1][min(23,x+1)]='#'
    return [''.join(r) for r in g]
add('DROPS',[hi(drops(0)),hi(drops(1))])
def splash(ps,t):                                   # drops thrown up out of the bucket: sideways speed, upward speed
    g=[['.']*24 for _ in range(21)]
    for vx,vy in ps:
        x=round(11.5+vx*t); y=round(20-vy*t+1.1*t*t)
        for a,b in ((0,0),(1,0),(0,-1),(1,-1),(0,-2)):
            if 0<=y+b<21 and 0<=x+a<24: g[y+b][x+a]='#'
    return [''.join(r) for r in g]
SMALL=((-1.6,5.2),(1.4,6.4),(3,4.2)); BIG=((-3,6),(-2.2,8),(-1.1,9.3),(0,7),(.9,9.6),(2.1,8.3),(3,6.4),(-1.6,5),(1.5,5.4))
add('SPLASH',[hi(splash(SMALL,t)) for t in (1.4,3)]+[hi(splash(BIG,t)) for t in (1,2.4,4.2,6)])
assert len(FR)<=NMAX,len(FR)
if __name__=='__main__':
    from pack import pack
    b=b''.join(bytes(f) for f in FR); open('../build/cell_spr.bin','wb').write(b); print('basement sprites',len(FR),'frames, packed',len(pack(b)))
    open('../build/cell_frames.inc','w').write(''.join(f'F_{k} = {v}\n' for k,v in NAMES.items()))
    im=Image.new('RGB',(28*12,24*3),PAL[15])
    for n,fr in enumerate(FR):
        k=[a for a,v in NAMES.items() if v<=N0+n][-1]; h=k in ('SPHANG','SPRUN','SPDEAD','HAND','DROPS','SPLASH'); own={'BASKET':6,'LIFTER':12,'DROPS':6,'SPLASH':14,'HAND':2}.get(k,0)
        for r in range(21):
            for i in range(24):
                v=fr[r*3+i//8]; c=(own if v>>(7-i%8)&1 else None) if h else {0:None,1:1,2:own,3:10}[v>>(6-(i%8)//2*2)&3]
                if c is not None: im.putpixel((n%12*28+2+i,n//12*24+1+r),PAL[c])
    im.resize((im.width*5,im.height*5),0).save('../build/cell_spr.png')
