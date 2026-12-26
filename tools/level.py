"""What all levels share: score line, bones, meatballs, and the level file (loads at $3700)."""
import font,re
K,W,R,C,P,G,B,Y,O,BR,LR,DG,MG,LG=0,1,2,3,4,5,6,7,8,9,10,11,12,15
BONE=[".KKK....KKK.","KYYYK..KYYYK","KYYYYKKYYYYK",".KYYYYYYYYK.",".KYYYYYYYYK.","KYYYYKKYYYYK","KYYYK..KYYYK",".KKK....KKK."]
BALL=["..KKKK..",".KOOOOK.","KOYOOOOK","KOOOOOOK","KOOOOOOK","KOOOOOOK",".KOOOOK.","..KKKK.."]
class Level:
    def __init__(s,p,number,name):
        s.p=p; s.n=number; s.name=name; s.attr=[0]*1000; s.items=[]; s.mice=[]; s.wall=[]; s.split=233; s.water=0; s.ring=[]; s.foe=('MOUSE1',12)
        p.rect(0,15,320,1,Y)
        for c,t,k in((1,'AMIGO',W),(8,'~~~',LR),(14,'000000',W),(23,'<>',Y),(25,'x00',W),(33,'L=%02d'%number,W)): s.text(c,0,t,k)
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
    def mouse(s,x,row,lo,hi): s.mice.append((x,row*8-21,lo,hi))
    def fish(s,x,y,lo,hi): s.mice.append((x,y,lo,hi)); s.foe=('FISH1',14)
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
        P+=[int(re.search(r'F_%s = (\d+)'%s.foe[0],open('../build/frames.inc').read())[1]),s.foe[1]]
        pad=lambda b,n: bytes(b).ljust(n,b'\0')
        open(f'../build/l{s.n}.bin','wb').write(pad(P,256)+pad(col,1024)+pad(s.attr,1024)+pad(b''.join(chars),2048)+bytes(scr))
