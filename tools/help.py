"""The page that tells how to play, on SPACE at the title: hires bitmap, two colours in a cell -> build/help.bin (colour RAM, screen, bitmap as the title in tools/pack.py), build/help.png"""
import font,sprites as sp
from PIL import Image
from c64pic import PAL
K,W,R,G,B,Y,LR,MG,LG,LBL=0,1,2,13,6,7,10,12,15,14
P=[[B]*320 for _ in range(200)]
def rect(x,y,w,h,c):
    for j in range(max(0,y),min(200,y+h)):
        for i in range(max(0,x),min(320,x+w)): P[j][i]=c
X={':':[0,0,24,24,0,24,24,0],',':[0,0,0,0,0,24,24,48],'+':[0,0,24,24,126,24,24,0],'?':[0,60,102,6,12,24,0,24]}
def text(c,row,s,k=W,big=1):
    for i,ch in enumerate(s):
        g=X.get(ch) or font.glyph(ch)
        for y in range(8):
            for x in range(8):
                if g[y]>>(7-x)&1: rect((c+i*big)*8+x*big,row*8+y*big,big,big,k)
def dog(name,x,y,flip=False,rows=None,own=MG):
    r=rows or [z for k,z,o in sp.SHEET if k==name][0]
    if flip: r=[z[::-1] for z in r]
    for j,z in enumerate(r):
        for i,ch in enumerate(z):
            if ch!='.': rect(x+i,y+j,1,1,{'#':K,'w':W,'p':LR,'g':own,'o':own}[ch])
def arrow(x,y,d):                                    # 16 x 16
    for i in range(8):
        for a in range(-i,i+1):
            u,v={'u':(a,i),'d':(a,15-i),'l':(i,a),'r':(15-i,a)}[d]
            if d in 'ud': rect(x+8+u,y+v,1,1,Y)
            else: rect(x+u,y+8+v,1,1,Y)
    {'u':lambda:rect(x+5,y+8,7,8,Y),'d':lambda:rect(x+5,y,7,8,Y),'l':lambda:rect(x+8,y+5,8,7,Y),'r':lambda:rect(x,y+5,8,7,Y)}[d]()
def button(x,y):                                     # the red one
    for j in range(16):
        for i in range(16):
            if (i-7.5)**2+(j-7.5)**2<62: rect(x+i,y+j,1,1,LR if (i-5)**2+(j-5)**2<8 else R)
if __name__=='__main__':
    text(8,0,'HOW TO PLAY',Y,2)
    ROWS=[('LEFT AND RIGHT','AMIGO RUNS'),('UP','JUMPS. HOLD IT: HIGHER'),('DOWN','DROPS DOWN FROM A SHELF'),('FIRE','BARKS! SCARES THE MICE'),('DOWN AND FIRE','FARTS! NOBODY LIKES THAT')]
    for i,(a,b) in enumerate(ROWS):
        y=24+i*24; rect(56,y,64,24,W); text(16,3+i*3,a,Y); text(16,4+i*3,b)
    y=28; arrow(8,y,'l'); arrow(32,y,'r'); dog('run1',76,25)
    arrow(20,y+24,'u'); dog('jump',76,48)
    arrow(20,y+48,'d'); rect(56,72,64,1,K); rect(56,73,64,3,8); rect(56,76,64,1,K); dog('jump',76,77)
    button(20,y+72); dog('bark',60,97); 
    for k in (0,1): 
        for j in range(-4-k*2,5+k*2): rect(88+k*7+(3-abs(j)*3//(5+k*2)),105+j,2,1,K)
    dog('mouse1',96,97,True)
    arrow(4,y+96,'d'); text(3,16,'+'); button(32,y+96); dog('fart',88,121); dog('cloud',62,119,own=G)
    text(1,19,'FIND ALL THE BONES. BARK AT THE MICE,'); text(1,20,'THEN RUN AND CATCH THEM. A LIFE HAS'); text(1,21,'THREE HEARTS, MEAT GIVES ONE BACK.'); text(1,22,'STUCK? LOOK FOR CLUES IN THE PICTURE!')
    text(1,24,'SPACE: BACK',LBL); text(24,24,'FIRE: START',LBL)
    bm=bytearray(8000); sc=bytearray(1000)
    for r in range(25):
        for c in range(40):
            q=[P[r*8+y][c*8+x] for y in range(8) for x in range(8)]; u=sorted(set(q),key=lambda k:-q.count(k))
            if len(u)>2:
                keep=u[:2]
                if K in u and K not in keep: keep[1]=K
                q=[v if v in keep else min(keep,key=lambda k:sum((a-b)**2 for a,b in zip(PAL[k],PAL[v]))) for v in q]; u=keep
            b=u[0]; f=u[1] if len(u)>1 else b
            if b!=B and f==B: b,f=f,b
            sc[r*40+c]=f<<4|b
            for y in range(8):
                bm[(r*40+c)*8+y]=sum((q[y*8+x]==f and f!=b)<<(7-x) for x in range(8))
                for x in range(8): P[r*8+y][c*8+x]=q[y*8+x]
    open('../build/help.bin','wb').write(bytes(bm)+bytes(sc)+bytes(1000))
    im=Image.new('RGB',(320,200)); im.putdata([PAL[v] for z in P for v in z]); im.resize((960,600),0).save('../build/help.png')
    from pack import pack
    t=bytes(1024)+bytes(sc)+bytes(24)+bytes(bm); print('help page',len(pack(t)),'bytes')
