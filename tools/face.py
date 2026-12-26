"""Loading picture: Amigo's face from ref/amigo-face.jpg, 20x16 cells, multicolor on blue. build/face_raw.bin: bitmap 320*8, screen 320, colours 320.
Also the wide letters for the text and one bone for the progress line."""
from PIL import Image,ImageDraw,ImageFilter
import numpy as np,itertools
from c64pic import PAL
import font
from splash import PALV,PL,lab
CW,CH=20,16; BG=6
im=Image.open('../ref/amigo-face.jpg').convert('RGB')
poly=[(466,195),(480,166),(505,160),(545,180),(583,228),(620,205),(680,190),(760,185),(850,198),(915,225),(960,255),(985,215),(1040,180),(1075,190),(1088,235),(1075,330),(1040,420),(1012,470),(1015,560),(990,650),(960,790),(560,790),(480,665),(500,600),(480,470),(500,380),(475,290)]
x0,y0,x1,y1=452,150,1102,790
m=Image.new('L',im.size); ImageDraw.Draw(m).polygon(poly,fill=255)
a=im.filter(ImageFilter.GaussianBlur(2)).crop((x0,y0,x1,y1)).resize((CW*4,CH*8),Image.BOX); mk=np.asarray(m.crop((x0,y0,x1,y1)).resize((CW*4,CH*8),Image.BOX))>127
z=np.asarray(a).astype(float); z=np.clip((z-26)*np.linspace(.8,1.75,CW*4)[None,:,None],0,255); g=z.mean(2,keepdims=True); z=np.where(g>150,150+(g-150)*.6,g)*.55+z*.45
B4=(np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47); z=np.clip(z+np.tile(B4,(CH*2,CW))[...,None]*22,0,255)
D=((lab(z)[:,:,None]-PL[None,None])**2*np.array([1.4,.8,.8])).sum(-1)
for c in range(16):
    if c not in (0,1,11,12,15,10): D[:,:,c]=1e9
D[~mk]=((PL-PL[BG])**2).sum(1)*3; D[~mk,BG]=0
EYE=[".KKKKKK.","KKOOOOKK","KOOKKOOK","KOKWKKOK","KOKKKKOK","KOKKKKOK","KOOKKOOK","KKOOOOKK",".KKKKKK."]
def eye(cx,cy):
    x=round((cx-x0)/(x1-x0)*CW*4)-4; y=round((cy-y0)/(y1-y0)*CH*8)-4
    for j,r in enumerate(EYE):
        for i,ch in enumerate(r):
            if ch!='.': D[y+j,x+i]=1e5; D[y+j,x+i,{'K':0,'O':8,'W':1}[ch]]=-3e4
eye(568,365); eye(937,398)
bm=bytearray(); sc=bytearray(); co=bytearray(); pic=np.zeros((CH*8,CW*4),int)
for r in range(CH):
    for c in range(CW):
        q=D[r*8:r*8+8,c*4:c*4+4].reshape(32,16); best=(1e18,())
        cand=[x for x in range(16) if x!=BG and q[:,x].min()<1e4]; cand+=[x for x in(0,11,12) if x not in cand][:max(0,3-len(cand))]
        for k in itertools.combinations(cand,3):
            e=np.minimum(q[:,BG],q[:,list(k)].min(1)).sum()
            if e<best[0]: best=(e,k)
        k=[BG]+list(best[1]); w=q[:,k].argmin(1); pic[r*8:r*8+8,c*4:c*4+4]=np.array(k)[w].reshape(8,4)
        used=[i for i in(1,2,3) if (w==i).any()]; 
        for i in(1,2,3):
            if i not in used: k[i]=0
        sc.append(k[1]<<4|k[2]); co.append(k[3])
        for y in range(8): bm.append(sum(int(w[y*4+x])<<(6-2*x) for x in range(4)))
open('../build/face_raw.bin','wb').write(bm+sc+co)
Image.fromarray(np.array(PAL,'uint8')[np.repeat(pic,2,1)]).resize((960,768),0).save('../build/face.png')
