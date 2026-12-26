"""What all levels share: score line, bones, meatballs, and the level file (loads at $3700)."""
import font
K,W,R,C,P,G,B,Y,O,BR,LR,DG,MG,LG=0,1,2,3,4,5,6,7,8,9,10,11,12,15
BONE=[".KKK....KKK.","KYYYK..KYYYK","KYYYYKKYYYYK",".KYYYYYYYYK.",".KYYYYYYYYK.","KYYYYKKYYYYK","KYYYK..KYYYK",".KKK....KKK."]
BALL=["..KKKK..",".KOOOOK.","KOYOOOOK","KOOOOOOK","KOOOOOOK","KOOOOOOK",".KOOOOK.","..KKKK.."]
class Level:
    def __init__(s,p,number,name):
        s.p=p; s.n=number; s.name=name; s.attr=[0]*1000; s.items=[]; s.mice=[]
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
    def bone(s,col,row,line=K): s.p.art(col*8,row*8,BONE,{'K':line,'Y':Y}); s.items.append((col,row,0,12))
    def ball(s,col,row,line=K): s.p.art(col*8,row*8,BALL,{'K':line,'O':O,'Y':Y}); s.items.append((col,row,1,8))
    def mouse(s,x,row,lo,hi): s.mice.append((x,row*8-21,lo,hi))
    def write(s,room,floor,start):       # room, floor = d021,d022,d023; start = x, row
        chars,scr,col,bad=s.p.convert(font.CHARS)
        s.p.image().resize((960,600),0).save(f'../build/{s.name}.png')
        print(s.name,len(chars),'chars',len(bad),'bad cells'); [print(' ',b) for b in bad[:30]]
        assert not bad and len(chars)<=256 and len(s.mice)==2 and len(s.items)<=6
        q=lambda f:[f(m) for m in s.mice]
        P=list(room)+list(floor)+[start[0],start[1]*8-21]
        P+=q(lambda m:m[0]&255)+q(lambda m:m[0]>>8)+q(lambda m:m[1])+q(lambda m:m[2]&255)+q(lambda m:m[2]>>8)+q(lambda m:m[3]&255)+q(lambda m:m[3]>>8)
        P+=[len(s.items),0]
        for f in(lambda i:i[0]*4+i[3]//2,lambda i:i[1]*8+4,lambda i:i[2],lambda i:(0x4800+i[1]*40+i[0])&255,lambda i:(0x4800+i[1]*40+i[0])>>8):
            P+=([f(i) for i in s.items]+[0]*6)[:6]
        pad=lambda b,n: bytes(b).ljust(n,b'\0')
        open(f'../build/l{s.n}.bin','wb').write(pad(P,256)+pad(col,1024)+pad(s.attr,1024)+pad(b''.join(chars),2048)+bytes(scr))
