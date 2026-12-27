"""Sprites of the backyard group: the deer (three multicolor sprites) and the hooded crows (black + multicolor).
They take the place of the crab and the big rat ($6400, frames 144-179) while these levels are in memory, see src/yard.asm."""
from sprites import *
from sprites import wide as dbl
N0=144; NMAX=36
# one letter = two pixels; '.' = the background shows, also for the eye and the nose
BODY1=["......gggggggggggggg....",
       "...ggggggggggggggggggg..",
       "..ggggggggggggggggggggg.",
       ".wgggggggggggggggggggggg",
       ".wwggggggggggggggggggggg",
       ".wwggggggggggggggggggggg",
       ".wwggggggggggggggggggggg",
       "..wggggggggggggggggggggg",
       "..ggggggggwwwwwwgggggggg",
       "..gggggg.wwwwwww.gggggg.",
       "...ggggg..........ggggg."]
def legs(ph):
    g=[['.']*24 for _ in range(10)]
    def leg(hx,bend,dx,c,lift=0):                   # hip, knee forward or back, hoof
        for y in range(10-lift):
            t=y/9; x=round(hx+dx*t+bend*(1-abs(2*t-1)))
            w=2 if y<3 else 1
            for i in range(w):
                if 0<=x+i<24: g[y][x+i]=c
            if y>=8-lift and 0<=x<24: g[y][x]='.' if y==9-lift and False else c
    P=[((-1,3,0),(1,-3,1),(0,-2,0),(0,3,1)),((0,1,0),(0,0,1),(0,1,1),(0,0,0)),((1,-3,1),(-1,3,0),(0,3,1),(0,-2,0)),((0,0,1),(0,1,0),(0,0,0),(0,1,1))][ph]
    for hx,(b,d,l) in zip((3,6,18,21),P): leg(hx,b,d,'g',l)
    return [''.join(r) for r in g]
HEAD=["....g..w....",
      "....w.w.....",
      "....wwg.w...",
      ".....w.w....",
      ".gg..gww....",
      ".gpg.ggg....",
      "..ggggggg...",
      "...ggg.gggg.",
      "...ggggggggg",
      "...gggggggg.",
      "...gggggww..",
      "..gggggw....",
      "..ggggg.....",
      "..ggggg.....",
      ".gggggg.....",
      ".gggggg.....",
      ".gggggg.....",
      "gggggggg....",
      "gggggggg....",
      "ggggggggg...",
      "ggggggggg..."]
EAT=["gggg........",
     "ggggg.......",
     "gggggg......",
     "ggggggg.....",
     ".ggggggg....",
     "..gggggg....",
     "...gggggg...",
     "....ggggg...",
     "....gggggg..",
     ".....ggggg..",
     ".gg..ggggg..",
     ".gpg.ggggg..",
     "w.ggggggggg.",
     ".wwgg.ggggg.",
     "w.wggggggggg",
     ".w.ggggggggg",
     "....gggggggw",
     "....ggggggww",
     ".....gggggg.",
     "......ggggg.",
     ".......ggg.."]
def one(rows): return multi(norm(dbl(rows)))+[0]
FR=[]; NAMES={}
def add(name,frames): NAMES[name]=N0+len(FR); FR.extend(frames)
mir=lambda rows:[r[::-1] for r in rows]
for side in (0,1):                                  # F_DEER + 8 * left: body 4 steps x (left half, right half)
    for ph in range(4):
        b=BODY1+legs(ph); b=mir(b) if side else b
        add('DEER' if (side,ph)==(0,0) else 'x',[one([r[:12] for r in b]),one([r[12:] for r in b])])
for n,h in (('DEERHEAD',HEAD),('DEEREAT',EAT)): add(n,[one(h),one(mir(h))])
# hooded crows, 12 double pixels wide, facing right; K = black
CROW=[["..K.K.......","..KKKK......","..KKKKK.....","..KKKKKK....","...KKKKK....","...KKKKKKKK.","....KKKKKwKK","KKgggKKKKKKK","KKKgggggKKKK","KKKggggggK..","..gggggggg..","...ggggg....","....g.g....."],
      ["............","............","............","............",".......KKKK.",".......KKwKK","KKKKKKKKKKKK","KKKKKKKKKKKK","KKKKKKKggK..","..KKggggggg.","...gggggg...","....g.g.....","............"],
      ["............","............","............","............",".......KKKK.","..ggggKKKwKK","KKgggKKKKKKK","KKKgKKKKKKKK","KKKKKKKKgK..","..KKKKKKgg..","..KKKKKgg...","..KKKK......","..K.K......."]]
def cro(rows,top=4): return edge(norm(["."*24]*top+dbl(rows)+["."*24]*(21-top-len(rows))))
for i,c in enumerate(CROW):
    r=cro(c)
    for q in (r,flip(r)): add('CROW' if i==0 and q is r else 'x',[black(q)+[0],multi(q,'crow')+[0]])
BAT=[["............","............","g....g.g...g","gg...ggg..gg","ggg.gwgw.ggg","gggggggggggg",".ggggpggggg.",".gg.gggg.gg.","..g..gg..g..","............"],
     ["............","............",".....g.g....",".....ggg....","....gwgw....","..gggggggg..",".ggggpggggg.","ggggggggggg.","gg.g.gg.g.gg","g.........g."]]
for i,c in enumerate(BAT): add('BAT' if i==0 else 'x',[one(["."*12]*5+c+["."*12]*6)])
assert len(FR)<=NMAX
if __name__=='__main__':
    from pack import pack
    b=b''.join(bytes(f) for f in FR); open('../build/yard_spr.bin','wb').write(b); print('yard sprites',len(FR),'frames, packed',len(pack(b)))
    open('../build/yard_frames.inc','w').write(''.join(f'F_{k} = {v}\n' for k,v in NAMES.items() if k!='x')+f'YSPRN = {len(FR)}\n')
    # preview: deer both ways, eating, crows
    im=Image.new('RGB',(300,130),PAL[6]); 
    def show(fr,x,y,own,hi=False):
        for r in range(21):
            for i in range(24):
                v=fr[r*3+i//8]
                c=(0 if v>>(7-i%8)&1 else None) if hi else {0:None,1:1,2:own,3:10}[v>>(6-(i%8)//2*2)&3]
                if c is not None and 0<=x+i<300 and 0<=y+r<130: im.putpixel((x+i,y+r),PAL[c])
    F0=lambda n,k=0: FR[NAMES[n]-N0+k]
    for ph in range(4): show(F0('DEER',ph*2),4+ph*72,24,8); show(F0('DEER',ph*2+1),28+ph*72,24,8); show(F0('DEERHEAD'),4+ph*72+36,7,8)
    show(F0('DEER',8),14,74,8); show(F0('DEER',9),38,74,8); show(F0('DEERHEAD',1),2,57,8)
    show(F0('DEER',2),76,74,8); show(F0('DEER',3),100,74,8); show(F0('DEEREAT'),76+38,74,8)
    for i in range(3): show(F0('CROW',i*4+1),160+i*30,70,15); show(F0('CROW',i*4),160+i*30,70,0,True); show(F0('CROW',i*4+3),160+i*30,95,15); show(F0('CROW',i*4+2),160+i*30,95,0,True)
    for i in range(2): show(F0('BAT',i),160+i*30,40,4)
    im.resize((1200,520),0).save('../build/yard_spr.png')
