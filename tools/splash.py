"""Title picture: Ulf's splash.jpg as a multicolor bitmap (160x200) with Amigo much bigger, own logo; the bottom three rows are hires text.
-> build/title.bin: bitmap 8000 + screen 1000 + colour 1000, and build/title.png"""
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
import numpy as np,itertools
from c64pic import PAL
import font
PALV=np.array([(0,0,0),(255,255,255),(136,57,50),(103,182,189),(139,63,150),(85,160,73),(64,49,141),(191,206,114),(139,84,41),(87,66,0),(184,105,98),(80,80,80),(120,120,120),(148,224,137),(120,105,196),(159,159,159)],float)
src=Image.open('../ref/splash.jpg').convert('RGB'); W,H=160,200; TOP,BOT=40,176
# ---- the kitchen, darker so that Amigo stands out
room=src.crop((97,240,963,780)).resize((W*2,BOT-TOP),Image.LANCZOS)
room=room.filter(ImageFilter.MedianFilter(5)); room=ImageEnhance.Color(room).enhance(1.25); room=ImageEnhance.Brightness(room).enhance(.9)
im=Image.new('RGB',(320,200)); im.paste(room,(0,TOP))
# ---- Amigo, cut out
EX1,EX2,EY=95,114,86; MICE=[(22,50),(34,74,'mouse2',True),(14,98),(121,50,'mouse1',True),(125,74,'mouse2'),(130,98,'mouse1',True)]
K=3; big=src.crop((380,460,660,780)).resize((840,960),Image.LANCZOS).filter(ImageFilter.GaussianBlur(2))
poly=[(372,60),(395,38),(430,43),(470,75),(500,130),(515,155),(560,150),(620,152),(645,150),(660,100),(690,60),(715,38),(745,48),(760,90),(752,150),(745,215),(722,250),(732,300),(730,350),(707,400),(702,450),(682,472),(694,520),(690,580),(667,640),(662,720),(640,790),(640,960),(330,960),(322,800),(300,810),(258,800),(256,730),(240,690),(250,640),(215,600),(190,600),(165,640),(125,710),(108,740),(108,795),(125,840),(45,840),(50,720),(63,640),(63,580),(78,490),(128,400),(180,358),(240,343),(340,347),(388,318),(420,280),(413,250),(383,220),(368,150)]
m=Image.new('L',big.size); ImageDraw.Draw(m).polygon(poly,fill=255)
Y0,Y1=32,700; sc=(BOT-TOP+4)/(Y1-Y0); w=round(840*sc)
dog=big.crop((0,Y0,840,Y1)).resize((w,BOT-TOP+4),Image.LANCZOS); mm=m.crop((0,Y0,840,Y1)).resize(dog.size,Image.LANCZOS)
a=np.asarray(dog).astype(float); g=a.mean(2,keepdims=True); a=np.clip((a-55)*1.35+50,0,255); dog=Image.fromarray(a.astype('uint8'))
X=92; im.paste(dog,(X,TOP-4),mm.point(lambda v:255 if v>127 else 0))
mask=Image.new('L',(320,200)); mask.paste(mm,(X,TOP-4))
# ---- to 160 wide, nearest colours with light ordered dithering
small=np.asarray(im.resize((W,H),Image.BOX)).astype(float); dm=np.asarray(mask.resize((W,H),Image.BOX))>127
B4=(np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47)
def lab(c):
    c=np.asarray(c,float)/255; c=np.where(c>.04045,((c+.055)/1.055)**2.4,c/12.92); m=np.array([[.4124,.3576,.1805],[.2126,.7152,.0722],[.0193,.1192,.9505]]); x=c@m.T/np.array([.95,1,1.089]); f=np.where(x>.008856,np.cbrt(x),7.787*x+16/116)
    return np.stack([116*f[...,1]-16,500*(f[...,0]-f[...,1]),200*(f[...,1]-f[...,2])],-1)
PL=lab(PALV); dith=np.tile(B4,(50,40))[...,None]
def quant(allowed,strength): 
    z=lab(np.clip(small+dith*strength,0,255)); d=((z[:,:,None]-PL[None,None])**2*np.array([1.4,1,1])).sum(-1); d[:,:,[c for c in range(16) if c not in allowed]]=1e9; return d
D=quant([0,2,8,9,10,11,12,15],12); DD=quant([0,1,11,12,15,8,9,10],22); D[dm]=DD[dm]
D[:TOP-6]=1e9; D[:TOP-6,:,0]=0
pic=np.zeros((H,W),int); free=np.zeros((25,40,3),int)
hard={}                                            # cells that are drawn by hand
def solve(r,c):
    q=D[r*8:r*8+8,c*4:c*4+4].reshape(32,16); base=q[:,0]; first=q.argmin(1); cand=[x for x in np.bincount(first,minlength=16).argsort()[::-1][:7] if x!=0 and (first==x).any()]
    best=(1e18,())
    for k in itertools.combinations(cand,min(3,len(cand))) if cand else [()]:
        e=np.minimum(base,q[:,list(k)].min(1)).sum() if k else base.sum()
        if e<best[0]: best=(e,k)
    k=list(best[1]); s=[0]+k; pic[r*8:r*8+8,c*4:c*4+4]=np.array(s)[q[:,s].argmin(1)].reshape(8,4); return k
# eyes by hand: amber ring, black pupil, white glint; mice from the game on the shelves
def want(x,y,k): D[y,x]=1e5; D[y,x,k]=-3e4
EYE=["..KKKK..",".KOYYOK.","KOYKKYOK","KOKWKKOK","KOKKKKOK",".KOKKOK.","..KKKK.."]
for ex,ey in ((EX1,EY),(EX2,EY)):
    for j,z in enumerate(EYE):
        for i,ch in enumerate(z):
            if ch!='.': want(ex+i,ey+j,{'K':0,'O':8,'Y':8,'W':1}[ch])
# the kitchen drawn by hand, like the levels: shelves with jars and plates, worktop, cupboards, tiled floor
bg=Image.new('P',(W,H),0); d=ImageDraw.Draw(bg); R=lambda x,y,w,h,k: d.rectangle((x,y,x+w-1,y+h-1),fill=k)
R(0,40,160,80,8)
rnd=__import__('random').Random(5)
for x,y in ((2,64),(8,68),(40,54),(46,58),(38,84),(44,88),(4,100),(128,64),(150,68),(136,90),(152,94),(52,52),(48,74)):   # a few bricks
    R(x,y,7,3,2); R(x,y+3,7,1,9)
R(0,40,160,9,9); R(0,48,160,1,0); R(0,40,160,1,0)
for x in range(0,160,20): R(x,41,1,7,0); R(x+3,43,9,1,8); R(x+8,46,7,1,8)
R(60,49,7,70,9); R(59,49,1,70,0); R(67,49,1,70,0); R(62,49,1,70,8)          # post
for k in range(14): R(46+k,49+k,1,4,9); R(46+k,53+k,1,1,0); R(68+13-k,49+k,1,4,9); R(68+13-k,53+k,1,1,0)
def shelf(x,y,w):
    R(x,y,w,1,0); R(x,y+1,w,1,7); R(x,y+2,w,2,9); R(x,y+4,w,1,0)
    for a in (x+4,x+w-7): R(a,y+5,3,4,9); R(a,y+9,2,1,0); R(a+3,y+5,1,3,0)
def jar(x,y,k,h=12,w=6): R(x,y-h,w,h,0); R(x+1,y-h+1,w-2,2,15); R(x+1,y-h+4,w-2,h-5,k); R(x+1,y-h+4,1,h-5,1)
def bowl(x,y,k,w=12):
    for j in range(6): R(x+j//2,y-6+j,w-(j//2)*2,1,k if j else 0)
    R(x+2,y-4,1,2,1)
def pot(x,y): R(x,y-8,12,8,0); R(x+1,y-7,10,6,12); R(x+2,y-7,2,5,15); R(x+1,y-9,10,1,0); R(x+5,y-10,2,1,0)
def plate(x,y): d.ellipse((x,y-12,x+8,y-1),fill=1,outline=0); d.ellipse((x+2,y-9,x+6,y-4),outline=15)
shelf(3,71,44); shelf(3,95,46); shelf(120,71,40); shelf(120,95,40)
jar(6,71,2); jar(14,71,7,10); jar(36,71,2,11)
jar(5,95,7); jar(12,95,2,11); bowl(20,95,10)
plate(142,71); plate(151,71); jar(133,71,2,10)
bowl(146,95,10); jar(137,95,7,12)
R(0,119,160,1,0); R(0,120,160,1,7); R(0,121,160,3,9); R(0,124,160,1,0)       # worktop
R(0,125,160,26,9)
for x in (1,21,41,121,141):                                                   # cupboard doors
    R(x,127,17,22,0); R(x+1,128,15,20,8); R(x+3,130,11,16,9); R(x+3,130,11,1,0); R(x+3,130,1,16,0); R(x+13,137,1,3,0)
R(0,150,160,1,0); R(0,151,160,25,15)                                          # floor
for y in (156,163,172): R(0,y,160,1,12)
for k in range(-14,15):
    for y in range(151,176): 
        x=80+int(k*(9+(y-151)*.45)); 
        if 0<=x<W: bg.putpixel((x,y),12)
jar(3,119,7,14,7); bowl(31,119,2,14); R(124,111,1,8,0); pot(145,119)
BG=np.asarray(bg)
for y in range(40,176):
    for x in range(W):
        if not dm[y,x]: D[y,x]=((PL-PL[BG[y,x]])**2).sum(1); D[y,x,BG[y,x]]=0
D[40:176][~dm[40:176]]*=.5
import sprites as sp
def mouse(x,y,name='mouse1',flip=False):
    rows=sp.edge(sp.norm(sp.M[name]))
    if flip: rows=[z[::-1] for z in rows]
    for j,z in enumerate(rows):
        for i in range(0,24,2):
            c=[q for q in z[i:i+2] if q!='.']
            if c: 
                k='#' if '#' in c else c[0]
                if 0<=x+i//2<W: (None if dm[y+j,x+i//2] else want)and want(x+i//2,y+j,{'#':0,'g':12,'w':15,'p':10}[k])
for a in MICE: mouse(*a)
for r in range(25):
    for c in range(40): solve(r,c)
# ---- the logo, drawn pixel by pixel from a bold font
def logo(text,y,h):
    f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',64); L=Image.new('L',(900,90)); ImageDraw.Draw(L).text((10,2),text,font=f,fill=255,stroke_width=2,stroke_fill=255)
    L=L.crop(L.getbbox()).resize((146,h),Image.LANCZOS); t=np.zeros((H,W),bool); t[y:y+h,7:153]=np.asarray(L)>120
    grow=lambda z,n:np.logical_or.reduce([np.roll(np.roll(z,i,1),j,0) for i in range(-n,n+1) for j in range(-n,n+1)])
    o=grow(t,1)&~t; sh=np.roll(np.roll(grow(t,1),1,1),2,0)&~t&~o
    ramp=[2,2,2,2,2,10,2,10,10,10,8,10,8,8,8,7,7,7,1,7,7,7,8,7,8,8,8,8,2,8,2,2,2,2]
    pic[sh]=0; pic[o]=1
    for yy in range(H):
        k=min(len(ramp)-1,(yy-y)*len(ramp)//h) if y<=yy<y+h else 0; pic[yy][t[yy]]=ramp[k]
logo("AMIGO'S QUEST",7,27)
# ---- bytes
bm=bytearray(8000); sc_=bytearray(1000); co=bytearray(1000); bad=0
for r in range(25):
    for c in range(40):
        q=pic[r*8:r*8+8,c*4:c*4+4]; u=[x for x in np.bincount(q.ravel(),minlength=16).argsort()[::-1] if x and (q==x).any()]
        if len(u)>3: 
            bad+=1; z=PL[u[3:]]; 
            for x in u[3:]: q[q==x]=min(u[:3],key=lambda k:((PL[k]-PL[x])**2).sum())
            u=u[:3]
        u+= [0]*(3-len(u)); mp={0:0,u[0]:1}; mp.setdefault(u[1],2); mp.setdefault(u[2],3); mp[0]=0
        i=r*40+c; sc_[i]=u[0]<<4|u[1]; co[i]=u[2]
        for y in range(8): bm[i*8+y]=sum(mp[q[y,x]]<<(6-2*x) for x in range(4))
view=np.repeat(pic,2,1)
# ---- hires text in rows 22-24
def text(row,s,cols):
    c0=(40-len(s))//2
    for i,ch in enumerate(s):
        g=font.glyph(ch); a=row*40+c0+i; sc_[a]=cols[i]<<4
        for y in range(8): bm[a*8+y]=g[y]; view[row*8+y,(c0+i)*8:(c0+i)*8+8]=[cols[i] if g[y]>>(7-x)&1 else 0 for x in range(8)]
for a in range(880,1000):
    sc_[a]=0; bm[a*8:a*8+8]=bytes(8)
view[176:]=0
if 1: s='PRESS FIRE ON JOYSTICK TO START'; text(22,s,[7 if 6<=i<10 else 1 for i in range(len(s))]); s='SPACE = HOW TO PLAY  H = HIGH SCORES'; text(23,s,[7 if i<5 or i==21 else 15 for i in range(len(s))]); s='CREATED BY MANVARG'; text(24,s,[7]*len(s))
open('../build/title.bin','wb').write(bytes(bm)+bytes(sc_)+bytes(co)); print('title: cells with too many colours',bad)
o=Image.fromarray(np.array(PAL,'uint8')[view]); o.resize((960,600),0).save('../build/title.png')
