"""Sprites of the evening in the living room: the robot vacuum cleaner (two sprites wide, two layers), a dust rat, a bone and a sock in the air. In the place of
the crab, frame 144 and on, see src/robot.asm."""
from sprites import *
N0=144; NMAX=36; FR=[]; NAMES={}
def add(name,frames): NAMES[name]=N0+len(FR); FR.extend([list(f)+[0]*(64-len(f)) for f in frames])
def pad(rows,bottom=0): n=21-len(rows)-bottom; return ["."*len(rows[0])]*n+rows+["."*len(rows[0])]*bottom
BODY_=["...KKKKKKKKKKKKKKKKKK...",
       "..KwwwwwwwwwwwwwwwwwwK..",
       ".KwwwwwwwwwwwwwwwwwwwwK.",
       "KwwwwwwwwwwwwwwKKKKKwwwK",
       "KwwwwwwwwwwwwwwKgKgKwwwK",
       "KwwwwwwwwwwwwwwKKKKKwwwK",
       "KKKKKKKKKKKKKKKKKKKKKKKK",
       ".KwwKwwwwwwwwwwwwwwwKwK.",
       "..KKKKKKKKKKKKKKKKKKKK.."]
TOP=["........KKKKKKKK........","........KgwwwwgK........"]
W1=["...KKK.....KKK.....K.K.K"]; W2_=["...KKK.....KKK....K.K.K."]
LID=["......KKK...............","......KwwKKK............","......KwwwwwKKK.........","......KKKwwwwwwKK.......",".......KpKKKwwwK........",".......KppppKKK.........",".......KppppppK........."]
r1=TOP+BODY_+W1; r2=TOP+BODY_+W2_; ch=LID+["...KKKKKppppppKKKKKKKK.."[:24]]+BODY_[1:]+W1
def four(rows):                                     # -> left black, left coloured, right black, right coloured
    z=wide(pad(rows)); o=[]
    for a in (0,24): h=[q[a:a+24] for q in z]; o+=[black(h),multi(h,'robot')]
    return o
add('ROBOT',[f for rows in (r1,r2,ch) for q in (rows,[z[::-1] for z in rows]) for f in four(q)])
DUST1=["...g..g.g...",".g.gggggg.g.","..gggggggg..",".ggwwggwwgg.","gggwKggwKggg",".gggggggggg.","g.ggKppKgg.g","..gggggggg..",".g..gg.gg..g"]
DUST2=["..g..g..g...","g..gggggg..g",".gggggggggg.","..gwwggwwgg.",".ggKwggKwggg","ggggggggggg.",".gggKppKggg.","g.gggggggg..","...gg.g..g.."]
add('DUST',[f for v in (DUST1,DUST2) for w in (put(v,11),) for f in (black(w),multi(w))])
BONE1=[".gg......gg.","gggg....gggg","gwwgggggwwgg",".gwwwwwwwwg.",".gggggggggg.","gggggggggggg","gggg....gggg",".gg......gg."]
BONE2=["......gg....",".....gggg...","....gwwggg..","....ggwwggg.",".....gwwgg..","...ggwwg....","..gggwwg....",".gggwwgg....","..gggwwg....","...gggg.....","....gg......"]
S1=["............","...wwww.....","...gggg.....","...wwww.....","...gggg.....","...wwww.....","...wwww.....","...wwww.....","...wwww.....","...wwww.....","...gwwwww...","..ggwwwggg..","..ggwwwggg..","..ggwwwggg..","...gwwwgg..."]
D=lambda rows,b=0: norm(["."*24]*(21-len(rows)-b)+[''.join(c*2 for c in z) for z in rows]+["."*24]*b)
add('BONE',[multi(D(BONE1)),multi(D(BONE2))]); add('SOCK',[multi(D(S1))])
assert len(FR)<=NMAX and all(len(f)==64 for f in FR),[len(f) for f in FR]
if __name__=='__main__':
    from pack import pack
    b_=b''.join(bytes(f) for f in FR); open('../build/rob_spr.bin','wb').write(b_); print('robot sprites',len(FR),'frames, packed',len(pack(b_)))
    open('../build/rob_frames.inc','w').write(''.join(f'F_{k} = {v}\n' for k,v in NAMES.items()))
    im=Image.new('RGB',(5*52,2*24),PAL[6])
    def dr(fr,x,y,h,own):
        for r in range(21):
            for i in range(24):
                v=fr[r*3+i//8]; c=(0 if v>>(7-i%8)&1 else None) if h else {0:None,1:1,2:own,3:10}[v>>(6-(i%8)//2*2)&3]
                if c is not None: im.putpixel((x+i,y+r),PAL[c])
    for n in range(6):
        for s in (0,1): dr(FR[n*4+s*2+1],n//2*52+s*24,n%2*22,0,(5,2,7)[n//2]); dr(FR[n*4+s*2],n//2*52+s*24,n%2*22,1,0)
    for n in (0,1): dr(FR[24+2*n+1],160+26*n,0,0,15); dr(FR[24+2*n],160+26*n,0,1,0); dr(FR[28+n],160+26*n,22,0,7)
    dr(FR[30],214,0,0,14)
    im.resize((im.width*4,im.height*4),0).save('../build/rob_spr.png')
