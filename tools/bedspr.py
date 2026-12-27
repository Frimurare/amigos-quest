"""Sprites of the bedroom group: moths, the dust bunny, the hand that carries Amigo out, snoring, the boat of the river. In the place of the crab and the big rat
($6400, frames 144-179), see src/bed.asm."""
from sprites import *
from sprites import wide as dbl
N0=144; NMAX=36; FR=[]; NAMES={}
def add(name,frames): NAMES[name]=N0+len(FR); FR.extend([list(f) for f in frames])
pad=lambda rows,top=0: ["............"]*top+rows+["............"]*(21-top-len(rows))
one=lambda rows: multi(norm(dbl(rows)))+[0]
hi=lambda rows: black(norm(rows))+[0]
def lined(rows):                                    # a pink-free black line cannot be had in these sprites: the own colour is the line
    o=[list(r) for r in rows]
    for y in range(21):
        for x in range(12):
            if rows[y][x]=='.' and any(0<=y+b<21 and 0<=x+a<12 and rows[y+b][x+a]!='.' for a,b in ((0,1),(0,-1),(1,0),(-1,0))): o[y][x]='g'
    return [''.join(r) for r in o]
hp=lambda rows,top,left=0: [("."*left+r).ljust(24,'.')[:24] for r in ["."*24]*top+rows+["."*24]*(21-top-len(rows))]
M1=["##....#..#....##","####...##...####","#####..##..#####",".##.##.##.##.##.",".##############.","..##.######.##..","...##########...","....########....","...###.##.###...","...##..##..##...",".......##......."]
M2=["......#..#......",".......##.......","....#..##..#....","...##.####.##...","...##########...","....########....","....##.##.##....","....########....",".....##..##.....",".....#....#.....","................"]
M3=["...##..##..##...","..############..","...##.####.##...","....########....",".....#.##.#....."]
add('MOTH',[hi(hp(M1,5,4)),hi(hp(M2,5,4))]); add('MOTHD',[hi(hp(M3,16,4))])
D1=["....w.gg.w..","..w.gggggg..","...gggwgggw.",".wggwggggg..","..gggKKgKKg.",".gggwKwgKwgg","..gggKKgKKg.",".wgggggggggw","..ggwggwgg..",".w.gggggg.w.","....w.gg...."]
D2=["...w.gg..w..",".w.gggggg.w.","..gggggwgg..",".gwgggggggw.","..ggKKgKKgg.","wgggKwgKwgw.","..ggKKgKKgg.",".gwggggggwg.","..gggwgggg..","..w.gggggw..",".w...gg.w..."]
nok=lambda q:[r.replace('K','p') for r in q]
add('DUST',[one(pad(nok(D1),10)),one(pad(nok(D2),10))])
PUFF=["............","..g...w..g..",".....g......",".w.g...g..w.","....w..g....",".g...g....g.","...g...w....","..w..g...g..","............"]
add('DPUFF',[one(pad(PUFF,9))])
# the hand comes from above: sleeve, then fist round the scruff of his neck
ARM=[".wwgwwwgww.."]*21
ARM=[('.wwwgwwgww..' if y%6<3 else '.wwgwwwgww..') for y in range(21)]
HAND=[".wwwgwwgww..",".wwgwwwgww..",".gggggggggg.",".wwwwwwwwww.",".gggggggggg.","..gppppppg..",".gpppppppppg",".gpppppppppg","gppppppppppg","gpgppgppgppg","gpgppgppgppg","gpgppgppgppg","gpgppgppgppg","gpgppgppgppg",".g.pg.pg.pg.","....g..g..g."]
add('ARM',[one(pad(ARM))]); add('HAND',[one(pad(HAND))])
Z=["######","...##.","..##..",".##...","######"]
def zz(f):
    g=[['.']*24 for _ in range(21)]
    for i,(x,y,big) in enumerate(((2,15,0),(8,9,0),(14,1,1))):
        x+=(0,1)[(f+i)%2]; y-=f%2
        rows=["########",".....##.","....##..","...##...","..##....",".##.....","########"] if big else Z
        for a,r in enumerate(rows):
            for b,ch in enumerate(r):
                if ch=='#' and 0<=y+a<21 and x+b<24: g[y+a][x+b]='#'
    return [''.join(r) for r in g]
add('ZZZ',[hi(zz(0)),hi(zz(1))])
add('AWAKE',[hi(hp(["..####","..####","..####","..####","...##.","...##.","......","...##.","...##."],3,6))])
BOAT=["........................","gg....................gg","gwgg................ggwg","gwwggggggggggggggggggwwg",".gwwwwwwwwwwwwwwwwwwwwg.",".gppppppppppppppppppppg.","..gwpwwpwwpwwpwwpwwpwg..","...gggggggggggggggggg...","....gggggggggggggggg...."]
def half(a): return one(pad([r[a:a+12] for r in BOAT],6))
add('BOAT',[half(0),half(12)])
assert len(FR)<=NMAX,len(FR)
if __name__=='__main__':
    from pack import pack
    b=b''.join(bytes(f) for f in FR); open('../build/bed_spr.bin','wb').write(b); print('bedroom sprites',len(FR),'frames, packed',len(pack(b)))
    open('../build/bed_frames.inc','w').write(''.join(f'F_{k} = {v}\n' for k,v in NAMES.items()))
    im=Image.new('RGB',(28*8,24*2),PAL[6])
    for n,fr in enumerate(FR):
        k=[a for a,v in NAMES.items() if v<=N0+n][-1]; h=k in ('MOTH','MOTHD','ZZZ','AWAKE'); own={'MOTH':15,'MOTHD':15,'DUST':12,'DPUFF':12,'BOAT':9,'ARM':0,'HAND':0}.get(k,1)
        for r in range(21):
            for i in range(24):
                v=fr[r*3+i//8]; c=(own if v>>(7-i%8)&1 else None) if h else {0:None,1:1,2:own,3:10}[v>>(6-(i%8)//2*2)&3]
                if c is not None: im.putpixel((n%8*28+2+i,n//8*24+1+r),PAL[c])
    im.resize((im.width*6,im.height*6),0).save('../build/bed_spr.png')
