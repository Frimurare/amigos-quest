"""What all levels share: score line, bones, meatballs, and the level file (loads at $3700)."""
import font,re
K,W,R,C,P,G,B,Y,O,BR,LR,DG,MG,LG=0,1,2,3,4,5,6,7,8,9,10,11,12,15
BONE=[".KKK....KKK.","KYYYK..KYYYK","KYYYYKKYYYYK",".KYYYYYYYYK.",".KYYYYYYYYK.","KYYYYKKYYYYK","KYYYK..KYYYK",".KKK....KKK."]
BALL=["..KKKK..",".KOOOOK.","KOYOOOOK","KOOOOOOK","KOOOOOOK","KOOOOOOK",".KOOOOK.","..KKKK.."]
class Level:
    def __init__(s,p,number,name):
        s.p=p; s.n=number; s.name=name; s.attr=[0]*1000; s.items=[]; s.mice=[]; s.wall=[]; s.split=233; s.water=0; s.ring=[]; s.foes=[]; s.exit=(0,0); s.kind=0; s.behind=[]; s.guest=0; s.mux=0; s.slots=[2,4,0,0]; s.guests=[]; s.door=None; s.open=None; s.extra=None; s.star=None; s.tiles=None; s.file='l%d'%number
        p.rect(0,15,320,1,Y)
        for c,t,k in((0,'AMIGOx3',W),(8,'~~~',LR),(14,'000000',W),(23,'<>',Y),(25,'x00',W),(33,'LEVEL',W),(38,'%02d'%number,Y)): s.text(c,0,t,k)
    def text(s,col,row,t,c):
        for i,ch in enumerate(t):
            g=font.glyph(ch)
            for y in range(8):
                for x in range(8):
                    if g[y]>>(7-x)&1: s.p.p[row*8+y][(col+i)*8+x]=c
    def stand(s,row,c0,c1,v=1):          # 1 = platform, 2 = floor
        for c in range(c0,c1): s.attr[row*40+c]=v
    def keep(s,col,row): s.wall.append([[s.p.p[row*8+y][x] for x in range(c*8,c*8+8)] for c in range(col,col+3) for y in range(8)])
    def bone(s,col,row,line=K): s.keep(col,row); s.p.art(col*8,row*8,BONE,{'K':line,'Y':Y}); s.items.append((col,row,0,12))
    def ball(s,col,row,line=K): s.keep(col,row); s.p.art(col*8,row*8,BALL,{'K':line,'O':O,'Y':Y}); s.items.append((col,row,1,8))
    def mouse(s,x,row,lo,hi): s.mice.append((x,row*8-21,lo,hi)); s.foes.append(('MOUSE1',12,1,128,0))
    def fish(s,x,y,lo,hi,colour=14,speed=128,bob=15): s.mice.append((x,y,lo,hi)); s.foes.append(('FISH1',colour,1,speed,bob))
    def rat(s,x,row,lo,hi):               # two halves side by side, cannot be hurt
        for i,h in enumerate('AB'): s.mice.append((x+24*i,row*8-21,lo+24*i,hi+24*i)); s.foes.append(('RAT%s1'%h,9,0,215,0))
    def thing(s,col,row,art,key,kind): s.keep(col,row); s.p.art(col*8,row*8,art,key); s.items.append((col,row,kind,12))
    def crab(s,x,y,lo,hi,lives): s.mice.append((x,y,lo,hi)); s.foes.append(('CRAB1',R,lives,128,0))
    def swim(s):                         # nobody that swims to and fro may go through the rock (attribute 3)
        if not s.water: return
        bob=[0,1,2,4,6,8,9,10,10,9,8,6,4,2,1,0]
        who=[(m,f[4]) for m,f in zip(s.mice,s.foes) if f[0]=='FISH1']+[(g[:4],g[4]) for g in s.guests if s.guest==3]
        for (x,y,lo,hi),b in who:
            for dy in {bob[i&b] for i in range(16)}:
                for row in range((y+dy+5)//8,(y+dy+16)//8+1):
                    for c in range(lo//8,(hi+23)//8+1): assert s.attr[row*40+c]!=3,(s.name,'swims through the rock',(x,y,lo,hi),c,row)
    def write(s,room,floor,start):       # room, floor = d021,d022,d023; start = x, row
        chars,scr,col,bad=s.p.convert(list(font.CHARS)+s.ring)
        s.p.image().resize((960,600),0).save(f'../build/{s.name}.png')
        wc,wk=[],[]                      # the wall behind each thing: three chars and colours
        for (col0,row,*_),w in zip(s.items,s.wall):
            for i in range(3):
                for y in range(8): s.p.p[row*8+y][(col0+i)*8:(col0+i)*8+8]=w[i*8+y]
                r1=s.p.cell(col0+i,row); assert r1,'wall behind a thing'
                if r1[0] not in chars: chars.append(r1[0])
                wc.append(chars.index(r1[0])); wk.append(r1[1])
        bc,bk=[],[]                      # single cells the program puts in later: eight rows of one letter each
        for t in s.behind:
            b1,m1,m2=s.p.regs(22); k=(set(x for z in t for x in z)-{b1,m1,m2}) or {1}; assert len(k)==1; f=k.pop(); m={b1:0,m1:1,m2:2}; m.setdefault(f,3)
            z=bytes(sum(m[x]<<(6-2*i) for i,x in enumerate(r)) for r in t)
            if z not in chars: chars.append(z)
            bc.append(chars.index(z)); bk.append(8|f)
        s.swim()
        print(s.name,len(chars),'chars',len(bad),'bad cells'); [print(' ',b) for b in bad[:30]]
        assert not bad and len(chars)<=256 and len(s.mice)==2 and len(s.items)<=6
        q=lambda f:[f(m) for m in s.mice]
        P=list(room)+list(floor)+[start[0],start[1]*8-21]
        P+=q(lambda m:m[0]&255)+q(lambda m:m[0]>>8)+q(lambda m:m[1])+q(lambda m:m[2]&255)+q(lambda m:m[2]>>8)+q(lambda m:m[3]&255)+q(lambda m:m[3]>>8)
        P+=[len(s.items),0]
        for f in(lambda i:i[0]*4+i[3]//2,lambda i:i[1]*8+4,lambda i:i[2],lambda i:(0x4800+i[1]*40+i[0])&255,lambda i:(0x4800+i[1]*40+i[0])>>8):
            P+=([f(i) for i in s.items]+[0]*6)[:6]
        P+=(wc+[0]*18)[:18]+(wk+[0]*18)[:18]
        P+=[s.split,s.water,len(font.CHARS) if s.ring else 0]
        fr=open('../build/frames.inc').read(); e=s.foes or [('MOUSE1',12,1,128,0)]*2
        P+=[int(re.search(r'F_%s = (\d+)'%z[0],fr)[1]) for z in e]
        for i in(1,2,3,4): P+=[z[i] for z in e]
        P+=list(s.exit)+[s.kind]
        assert len(P)==106
        P+=(bc+[0]*6)[:6]+(bk+[0]*6)[:6]
        P+=[s.guest,s.mux]+s.slots          # uninvited guests, src/guests.asm: x, y, min, max, bob
        gs=(s.guests+[(0,0,0,0,0)]*2)[:2]; q=lambda f:[f(m)&255 for m in gs]
        for f in (lambda m:m[0],lambda m:m[0]>>8,lambda m:m[1],lambda m:m[2],lambda m:m[2]>>8,lambda m:m[3],lambda m:m[3]>>8,lambda m:m[4]): P+=q(f)
        assert len(P)==140
        if s.door:                          # rows of (even, odd, colour), lever, meatball: cells as 8 bytes
            def ch(z):
                if z not in chars: chars.append(z)
                return chars.index(z)
            rows,lever,bonus=s.door
            for i in(0,1): P+=[ch(z[i]) for z in rows]
            P+=[z[2] for z in rows]
            for cells,(c0,r0),(x,y) in (lever,bonus): a=0x4800+r0*40+c0; P+=[ch(z) for z in cells]+[a&255,a>>8,x,y]
            assert len(P)==208 and len(chars)<=256; print(s.name,len(chars),'chars with the open door')
        if s.open:                          # kitchen cupboard, LV+208: 6 rows of 5 cells
            P+=[0]*(208-len(P)); b1,m1,m2=s.p.regs(4); m={b1:0,m1:1,m2:2,Y:3}
            for t in s.open:
                z=bytes(sum(m[r[i*2]]<<(6-2*i) for i in range(4)) for r in t)
                if z not in chars: chars.append(z)
                P.append(chars.index(z))
            assert len(P)==238 and len(chars)<=256; print(s.name,len(chars),'chars with the open cupboard')
        if s.extra:                         # the backyard, LV+140: things of two cells (col, row, chars and colours behind), branches that break
            n=len(s.extra['things']); z=[]
            for c,row,w in s.extra['things']:
                e=[]
                for i in (0,1):
                    for y in range(8): s.p.p[row*8+y][(c+i)*8:(c+i)*8+8]=w[i*8+y]
                    r1=s.p.cell(c+i,row); assert r1,'wall behind a thing'
                    if r1[0] not in chars: chars.append(r1[0])
                    e.append((chars.index(r1[0]),r1[1]))
                z.append((c,row,e[0][0],e[1][0],e[0][1],e[1][1]))
            P+=[n]
            for i in range(6): P+=([a[i] for a in z]+[0]*14)[:14]
            br=s.extra['thin']; P+=[len(br)]+([b[0] for b in br]+[0]*4)[:4]+([b[1] for b in br]+[0]*4)[:4]
            P+=[len(font.CHARS)+s.star if s.star is not None else 0]
            assert len(P)==235 and n<=14 and len(br)<=4 and len(chars)<=256; print(s.name,len(chars),'chars with what is behind the things')
        if s.tiles is not None:             # cells the program puts in by itself: {name: [(8 bytes, colour), ...]} -> numbers in s.tnum
            s.tnum={}
            for n,cs in s.tiles.items():
                for z,_ in cs:
                    if z not in chars: chars.append(z)
                s.tnum[n]=([chars.index(z) for z,_ in cs],[k for _,k in cs])
            assert len(chars)<=256,len(chars); print(s.name,len(chars),'chars with the moving parts')
        pad=lambda b,n: bytes(b).ljust(n,b'\0')
        open(f'../build/{s.file}.bin','wb').write(pad(P,256)+pad(col,1024)+pad(s.attr,1024)+pad(b''.join(chars),2048)+bytes(scr))
