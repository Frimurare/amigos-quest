"""The ending: Amigo asleep by the stove, from ref/ending.png. 40x22 cells multicolor bitmap on black, three rows of text below.
Every part of the room has its own colours, light and contrast. Polygons are in 1400 x 788."""
import sys,itertools
from PIL import Image,ImageFilter,ImageDraw
import numpy as np
from c64pic import PAL
from splash import PL,lab
CW,CH=40,22; H,W=CH*8,CW*4; S=1672/1400
im=Image.open('../ref/ending.png').convert('RGB')
DOG=[(618,383),(655,393),(725,430),(770,405),(835,385),(850,320),(878,264),(905,253),(932,285),(943,330),(942,372),(1050,343),(1150,337),(1230,349),(1300,385),(1342,435),(1330,455),(1240,480),(1150,520),(1080,545),(960,565),(900,582),(830,602),(760,582),(700,552),(685,500),(672,470),(640,420)]
BED=[(465,640),(480,570),(520,505),(600,430),(700,385),(790,358),(960,340),(1100,335),(1400,333),(1400,788),(640,788),(540,745),(480,700)]
STOVE=[(150,30),(215,5),(420,5),(482,40),(465,470),(495,580),(150,592),(158,470),(175,60)]
FIRE=[(252,250),(422,250),(422,404),(252,404)]
CAB=[(533,136),(992,136),(992,350),(533,470)]
RADIO=[(1046,254),(1294,254),(1294,340),(1046,340)]
SILL=[(616,0),(1296,0),(1296,72),(616,72)]
WIN=[(0,0),(140,0),(140,470),(0,480)]
FLOOR=[(0,560),(150,545),(490,575),(470,640),(480,700),(640,788),(0,788)]
#        polygon, colours, gain, gamma, saturation, dither
PARTS=[('wall',None,(0,9,8,7),1.45,.95,1.0,30),('win',WIN,(0,6,14,4,10,11,9,8,2),1.5,.85,1.2,24),('floor',FLOOR,(0,9,2,8,7),1.25,.9,1.1,38),('cab',CAB,(0,9,2,8,7,10),1.3,.9,1.0,34),
 ('sill',SILL,(0,9,2,11,12,15,1,8),1.25,.8,.8,26),('radio',RADIO,(0,11,12,15,1,9),1.3,.8,.5,22),('stove',STOVE,(0,11,9,12,8,15),1.9,.75,.75,30),('fire',FIRE,(0,9,2,8,7,1,10),1.5,.9,1.25,20),
 ('bed',BED,(11,12,15,1,8,10,7,0),1.75,.85,.75,34),('dog',DOG,(0,11,9,8,10,12),1.5,.95,.7,24)]
def mask(poly):
    m=Image.new('L',(1400,788),0); ImageDraw.Draw(m).polygon(poly,fill=255); return np.asarray(m.crop((0,6,1400,776)).resize((W,H),Image.BOX))>127
a=np.asarray(im.crop((0,round(6*S),1672,round(776*S))).filter(ImageFilter.UnsharpMask(7,110,2)).resize((W,H),Image.LANCZOS)).astype(float)
B=np.tile(np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47,(H//4,W//4))[...,None]
D=np.zeros((H,W,16)); part=np.empty((H,W),object)
for n,poly,cols,gain,gamma,sat,dith in PARTS:
    z=np.clip(a/255,0,1)**gamma*gain; g=z.mean(2,keepdims=True); z=np.clip((g+(z-g)*sat)*255,0,255)
    d=((lab(np.clip(z+B*dith,0,255))[:,:,None]-PL[None,None])**2*np.array([1.2,1,1])).sum(-1)
    d[:,:,[c for c in range(16) if c not in cols]]+=6000
    m=mask(poly) if poly else np.ones((H,W),bool); D[m]=d[m]; part[m]=n
def want(x,y,k):
    if 0<=x<W and 0<=y<H: D[y,x]=2e4; D[y,x,k]=-6e3
# ---- by hand: the bricks
for y in range(0,80):
    for x in range(W):
        if part[y,x]!='wall' or x<58: continue
        row,ry=divmod(y+3,8); rx=(x+(6 if row%2 else 0))%12
        near=max(0,1-(((x-58)/62)**2+((y-10)/70)**2)**.5)              # light from the stove and the lamp
        if ry==7 or rx==11: k=9 if near<.5 else 8
        else: k=7 if (B[y,x,0]+.5)<near*1.25+(.12 if ry==0 else 0) else 8
        if (ry==7 or rx==11) and near<.12: k=0
        want(x,y,k)
# ---- Amigo's face: the shut eye, the nose, the mouth, the light of the fire along his forehead
def art(x0,y0,rows,key):
    for j,z in enumerate(rows):
        for i,ch in enumerate(z):
            if ch!='.': want(x0+i,y0+j,key[ch])
KEY={'K':0,'d':11,'g':12,'l':15,'p':10,'o':8}
art(89,111,["............dg..","...........ggd..","..........ggdKK.","l........lgKKK..","gl......lgKKK...","Kgll..llgKKK....","KKggllggKKKK....","..KKKKKKKK......"],KEY)
art(82,123,["..dggggd....","dgggKKgggd..","ggKKKKKKggd.","gKKggKKKKKgd","dKKKKKKKgKKd",".dKKKKKgdKd.","..dddddd...."],KEY)
for y in range(60,96):                               # pink inside the ear
    for x in range(W):
        if part[y,x]=='dog' and 100<=x<=105 and D[y,x,10]<D[y,x,0]+2500: D[y,x,10]-=2600
for y0,k in ((139,9),(150,9),(163,9)):               # floor boards
    for x in range(0,58):
        y=y0+x//24
        if y<H and part[y,x]=='floor' and D[y,x].argmin()!=7: want(x,y,k)
def convert(name='end'):
    pic=np.zeros((H,W),int); bm=bytearray(); sc=bytearray(); co=bytearray()
    for r in range(CH):
        for c in range(CW):
            q=D[r*8:r*8+8,c*4:c*4+4].reshape(32,16); near=set(q.argmin(1)); order=np.argsort(np.minimum(q,q.min(1,keepdims=True)+900).sum(0))
            cand=[x for x in range(1,16) if x in near or x in order[:5]]; cand+=[x for x in range(1,16) if x not in cand][:max(0,3-len(cand))]; best=(1e18,())
            for k in itertools.combinations(cand,3):
                e=np.minimum(q[:,0],q[:,list(k)].min(1)).sum()
                if e<best[0]: best=(e,k)
            k=[0]+list(best[1]); w=q[:,k].argmin(1); pic[r*8:r*8+8,c*4:c*4+4]=np.array(k)[w].reshape(8,4)
            sc.append(k[1]<<4|k[2]); co.append(k[3])
            for y in range(8): bm.append(sum(int(w[y*4+x])<<(6-2*x) for x in range(4)))
    Image.fromarray(np.array(PAL,'uint8')[np.repeat(pic,2,1)]).resize((1280,704),0).save(f'../build/{name}.png'); return bm,sc,co,pic
# ---- the fire: NF pictures of 5 x 5 cells, colours black red orange yellow. bitmap bytes only, the colours stay
GLOWS=(0,1,0,0,2,1,0,1); NF=8; FC,FR,FW,FH=7,7,5,5; X0,X1,Y0,Y1=29,48,57,90
import math
def noise(seed):                                    # smooth, comes round again after 32 lines
    g=np.random.RandomState(seed).rand(8,12)
    def f(x,y): 
        y=y%32/4; x=x/2.2; i,j=int(y),int(x); a,b=y-i,x-j; a=a*a*(3-2*a); b=b*b*(3-2*b); q=lambda m,n:g[m%8,n%12]
        return (q(i,j)*(1-b)+q(i,j+1)*b)*(1-a)+(q(i+1,j)*(1-b)+q(i+1,j+1)*b)*a
    return f
N1,N2=noise(4),noise(11)
LOGS=["..oeo.....oeeo.....".replace('.','r'),"rooeeoorroooeeoorro","rrrrooeerrrroooorrr","KrrrrKKrrrrrKKrrrrK","eoorrroeeorrrroeeor","rrroorrrrroorrrrroo","KrrrrrrKKrrrrrrrKKK"]
assert all(len(z)==X1-X0 for z in LOGS)
def fire(f,pic):
    o=pic[FR*8:(FR+FH)*8,FC*4:(FC+FW)*4].copy()
    for y in range(FR*8,(FR+FH)*8):
        for x in range(FC*4,(FC+FW)*4):
            if not(X0<=x<X1 and Y0<=y<Y1): o[y-FR*8,x-FC*4]=8 if o[y-FR*8,x-FC*4] else 0; continue
            up=(Y1-7-y)/26; mid=1-abs(x-38.0)/11.5; k=0
            t=.55+.75*mid-up*1.35+(N1(x,y+f*4)-.5)*1.25+(N2(x+3,y*1.0+f*8)-.5)*.55
            if y>=Y1-7:                             # glowing logs
                ch=LOGS[y-(Y1-7)][x-X0]; h=(x*7+y*5)%8
                o[y-FR*8,x-FC*4]={'K':0,'r':2,'o':8,'e':(7,7,8,8,8,2,8,8)[(h+f)%8]}[ch]; continue
            k=7 if t>.92 else 8 if t>.55 else 2 if t>.3 else 0
            if k and k<7 and y<Y1-7 and (x+y)%2 and t<(.62 if k==8 else .4): k=2 if k==8 else 0
            o[y-FR*8,x-FC*4]=k
    return o
CODE={0:0,2:1,8:2,7:3}                              # screen $28, colour 7
def fire_bytes(o): return bytes(sum(CODE[o[r*8+y,c*4+x]]<<(6-2*x) for x in range(4)) for r in range(FH) for c in range(FW) for y in range(8))
def game(bm,sc,co,pic):                              # the files for title/ending.asm
    import json
    fr=[fire_bytes(fire(f,pic)) for f in range(NF)]
    for r in range(FH):
        for c in range(FW):
            i=(FR+r)*CW+FC+c; bm[i*8:i*8+8]=fr[0][(r*FW+c)*8:(r*FW+c)*8+8]; sc[i]=0x28; co[i]=7
    pos=[]
    for r in range(17,22):
        for c in range(6,13):
            z=pic[r*8:r*8+8,c*4:c*4+4]==7; i=r*CW+c
            if not z.any() or not (part[r*8:r*8+8,c*4:c*4+4][z]=='floor').all(): continue
            k=[None,sc[i]>>4,sc[i]&15,co[i]]; j=k.index(7)
            if j!=3:                                # yellow must be the colour in the colour ram
                k[j],k[3]=k[3],7; sc[i]=k[1]<<4|k[2]; co[i]=7
                for y in range(8): b=bm[i*8+y]; bm[i*8+y]=sum(({j:3,3:j}.get(b>>q&3,b>>q&3))<<q for q in (0,2,4,6))
            pos.append((r,c))
    col=[[7 if not G or not((r+c+f)%2 or G>1) else 8 if G>1 and (r+c)%3==0 else 10 for r,c in pos] for f,G in enumerate(GLOWS)]
    json.dump({'pos':[(r-17)*40+c for r,c in pos],'col':col},open('../title/end_glow.json','w'))
    sc+=bytes([0x10]*15+[0xf0]*25+[0x70]*40+[0xb0]*40); co+=bytes(120); bm+=bytes(960)
    open('../title/end_pic.bin','wb').write(bytes(co)+bytes(24)+bytes(sc)+bytes(24)+bytes(bm)); open('../title/end_fire.bin','wb').write(b''.join(fr)); print('glowing cells',len(pos))
if __name__=='__main__':
    q=convert(); game(bytearray(q[0]),bytearray(q[1]),bytearray(q[2]),q[3]); pic=q[3]; import font
    v=np.zeros((200,320),int); v[:H]=np.repeat(pic,2,1)
    fr=[fire(f,pic) for f in range(NF)]; data=[fire_bytes(o) for o in fr]; open('../build/end_fire.bin','wb').write(b''.join(data)); print('fire',len(b''.join(data)),'bytes')
    def text(row,t,k,c=None):
        c=(40-len(t))//2 if c is None else c
        for i,ch in enumerate(t):
            g=font.glyph(ch)
            for y in range(8):
                for x in range(8):
                    if g[y]>>(7-x)&1: v[row*8+y,(c+i)*8+x]=k[i%len(k)] if isinstance(k,list) else k
    text(22,'SCORE 024650',1,1); text(22,'BEST',15,24); text(22,'AMIGO',[7,1,7,8,10],29); text(24,'PRESS FIRE TO START AGAIN',11)
    GLOW=(v[136:176,56:92]==7).copy(); Image.fromarray(np.array(PAL,'uint8')[v]).resize((1280,800),0).save('../build/end_text.png')
    for f in range(NF*2):
        w=v.copy(); w[FR*8:(FR+FH)*8,FC*8:(FC+FW)*8]=np.repeat(fr[f%NF],2,1)
        g=w[136:176,48:100]; c=np.arange(40)[:,None]; 
        if GLOWS[f%NF]:                              # colour ram of whole cells: every second cell, then all of them
            for r in range(17,22):
                for c in range(6,13):
                    if (r+c+f)%2 or GLOWS[f%NF]>1: z=w[r*8:r*8+8,c*8:c*8+8]; z[(z==7)&(np.repeat(np.repeat(part,2,1)[r*8:r*8+8,c*8:c*8+8][:,::1],1,1)=='floor')]=8 if GLOWS[f%NF]>1 and (r+c)%3==0 else 10
        Image.fromarray(np.array(PAL,'uint8')[w]).resize((1280,800),0).save('../build/endf_%02d.png'%f)
