"""Sprites of the office: a computer mouse that has come alive, a sheet of paper and the plane it becomes, the office chair (2 x 2 sprites, three views), a drop of
hot coffee. In the place of the crab, frame 144 and on, see src/office.asm."""
from sprites import *
N0=144; NMAX=36; FR=[]; NAMES={}
def add(name,frames): NAMES[name]=N0+len(FR); FR.extend([list(f)+[0]*(64-len(f)) for f in frames])
two=lambda rows: [black(rows),multi(rows)]
D=lambda rows,t: norm(["."*24]*t+[''.join(c*2 for c in z).ljust(24,'.') for z in rows]+["."*24]*(21-t-len(rows)))
M0=["....wwwww...","..wwwwwggww.","wwwwwwwggwww","wwwwwwwwwwww","wwwwwwwwwwww"]
M1=[".K.........."]+["K..........."]+["K..........."]
def mouse(tail):
    top=[list("."*24) for _ in range(21)]
    body=["......wwwwwwwwwwww......","...wwwwwwwwwwwwggggww...","..wwwwwwwwwwwwwggggwwww.","..wwwwwwwwwwwwwwwwwwwwww","..wwwwwww##wwwww##wwwwww","..wwwwwwwwwwwwwwwwwwwwww","...wwwwwwwwwwwwwwwwwwww."]
    rows=["."*24]*14+[z if 1 else z for z in body]
    rows=[z for z in rows]; r=[list(z) for z in edge(norm(fix(rows)))]
    for x,y in tail: r[y][x]='#'; r[y][x+1]='#'
    return [''.join(z) for z in r]
def fix(rows):                                      # pairs of equal pixels in the coloured layer
    o=[]
    for z in rows:
        s=''
        for i in range(0,24,2):
            a,b=z[i],z[i+1]
            if a!=b and '#' not in (a,b): a=b=(a if a!='.' else b) if '.' not in (a,b) else '.'
            s+=a+b
        o.append(s)
    return o
T1=[(0,16),(0,15),(1,14),(2,13),(4,12),(6,12)]; T2=[(1,16),(0,15),(0,14),(0,13),(1,12),(3,11)]
m1,m2=mouse(T1),mouse(T2)
add('CMOUSE',[f for v in (m1,m2) for w in (v,flip(v)) for f in two(w)])
SHEET_=["............","wwwwwwwwww..","wggwgggwww..","wwwwwwwwww..","wgggggwgww..","wwwwwwwwww.."]
PLANE=["..........ww","........wwww",".....wwwwwg.","..wwwwwwwg..","wwwwwwwgg...","..gggggww...",".....ggw....","......w....."]
def plane():                                        # flies to the left
    r=["."*24]*8+["....................ww..","................wwwwww..","............wwwwwwww....","......wwwwwwwwwwww......","wwwwwwwwwwwwwwwwgg......","....gggggggggggg........","..........ggggww........","............ww.........."]
    return edge(norm(r+["."*24]*(21-len(r))))
add('PAPER',two(edge(D(SHEET_,8)))+two(plane()))
# the chair: 48 x 42, black. The upper half is one colour, the lower one has shining legs
def blank(): return [['.']*48 for _ in range(42)]
def R_(g,x,y,w,h,c='#'):
    for j in range(y,y+h):
        for i in range(x,x+w):
            if 0<=i<48 and 0<=j<42: g[j][i]=c
def side():
    g=blank(); R_(g,8,0,8,1); R_(g,7,1,10,6); R_(g,9,7,3,2); R_(g,8,9,8,12); R_(g,7,9,2,8); R_(g,9,15,8,8)
    R_(g,18,12,16,3); R_(g,24,15,3,5); R_(g,16,12,2,1)                      # the arm rest
    R_(g,10,19,30,5); R_(g,12,18,26,1); R_(g,14,24,22,1); legs(g); return g
def front():
    g=blank(); R_(g,17,0,14,1); R_(g,16,1,16,6); R_(g,22,7,4,2); R_(g,14,9,20,10); R_(g,16,8,16,1)
    R_(g,7,12,3,8); R_(g,38,12,3,8); R_(g,5,11,7,2); R_(g,36,11,7,2)
    R_(g,10,19,28,5); R_(g,12,18,24,1); R_(g,14,24,20,1); legs(g); return g
def legs(g):
    R_(g,22,25,4,7); R_(g,22,25,2,7,'w')
    for i in range(18):
        y=31+i//4; R_(g,24+i,y,2,2); R_(g,23-i,y,2,2)
        if i%2==0: R_(g,24+i,y,2,1,'w'); R_(g,22-i,y,2,1,'w')
    R_(g,22,31,4,8); R_(g,22,31,2,7,'w')
    for x in (4,22,40): R_(g,x,37,6,4); R_(g,x+1,41,4,1); R_(g,x+2,38,2,1,'w')
def bits(g,x0,y0): return [sum((g[y0+y][x0+B*8+b]!='.')<<(7-b) for b in range(8)) for y in range(21) for B in range(3)]
def low(g,x0):                                      # own colour black, 01 = white
    o=[]
    for y in range(21,42):
        for B in range(3):
            v=0
            for i in range(4):
                a=g[y][x0+B*8+i*2:x0+B*8+i*2+2]; c=1 if 'w' in a else 2 if '#' in a else 0; v|=c<<(6-2*i)
            o.append(v)
    return o
s=side(); f=front(); b=[z[::-1] for z in s]
for y in range(42):
    for x in range(0,48,2):
        if 'w' in b[y][x:x+2]: b[y][x]=b[y][x+1]='w'
add('CHAIR',[k for g in (s,f,b) for k in (bits(g,0,0),low(g,0),bits(g,24,0),low(g,24))])          # sprites 2 3 4 5
DR1=["....g.......","....gg......","...ggg......","...gwgg.....","...ggg......"]; DR2=["............","..g.........","..ggg.......","..gwggg.....","...ggg......"]
add('DROP',[multi(D(DR1,8)),multi(D(DR2,8))])
assert len(FR)<=NMAX and all(len(f)==64 for f in FR),[len(f) for f in FR]
if __name__=='__main__':
    from pack import pack
    b_=b''.join(bytes(f) for f in FR); open('../build/off_spr.bin','wb').write(b_); print('office sprites',len(FR),'frames, packed',len(pack(b_)))
    open('../build/off_frames.inc','w').write(''.join(f'F_{k} = {v}\n' for k,v in NAMES.items()))
    im=Image.new('RGB',(9*50,46),PAL[15])
    def dr(fr,x,y,h,own):
        for r in range(21):
            for i in range(24):
                v=fr[r*3+i//8]; c=(0 if v>>(7-i%8)&1 else None) if h else {0:None,1:1,2:own,3:10}[v>>(6-(i%8)//2*2)&3]
                if c is not None: im.putpixel((x+i,y+r),PAL[c])
    for n in range(4): dr(FR[2*n+1],n%2*26,n//2*22,0,2); dr(FR[2*n],n%2*26,n//2*22,1,0)
    for n in (4,5): dr(FR[2*n+1],56,(n-4)*22,0,12); dr(FR[2*n],56,(n-4)*22,1,0)
    for n in range(3):
        k=12+4*n; x=90+n*52; dr(FR[k],x,0,1,0); dr(FR[k+1],x,21,0,0); dr(FR[k+2],x+24,0,1,0); dr(FR[k+3],x+24,21,0,0)
    dr(FR[24],260,0,0,9); dr(FR[25],260,22,0,9)
    im.resize((im.width*3,im.height*3),0).save('../build/off_spr.png')
