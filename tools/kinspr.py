"""Sprites of the Rat King: a white rat with a crown, an ermine collar and a red robe, seen from the front, 2 x 2 sprites (the upper two have yellow as own colour, the lower two
red). A crown by itself, cheese, a rat of the guard."""
from newlev import *
import math
S=Sheet(); W2,H2=24,42
def canvas(): return [['.']*W2 for _ in range(H2)]
def ell(c,cx,cy,rx,ry,k,y0=0,y1=H2):
    for y in range(max(0,y0),min(H2,y1)):
        for x in range(W2):
            if ((x+.5-cx)/rx)**2+((y+.5-cy)/ry)**2<=1: c[y][x]=k
def r(c,x,y,w,h,k):
    for j in range(max(0,y),min(H2,y+h)):
        for i in range(max(0,x),min(W2,x+w)): c[j][i]=k
def crown(c,x,y):                                    # 12 x 9, own colour
    for i in range(9):
        for k in range(12):
            if i>=5 or i>=[0,3,5,4,2,0,0,2,4,5,3,0][k]: c[y+i][x+k]='g'
    for k in (1,5,6,10): c[y+6][x+k]='p'
    c[y][x+5]=c[y][x+6]='w'
def head(crowned,eyes,mouth):
    c=canvas()
    for x in (4,20): ell(c,x,12,3.6,5.2,'w'); ell(c,x,12,2.2,3.4,'p')
    ell(c,12,15,7.6,7.6,'w',7)
    if crowned: r(c,5,0,14,9,'.'); crown(c,6,0)
    else:
        for x in (10,12,14): r(c,x,6,1,2,'w')        # three hairs
    for x in (8,14):                                 # eyes
        if eyes=='dizzy':
            for x1,y1 in ((0,12),(1,13),(0,14),(1,12),(0,13),(1,14)): c[y1][x+x1]='p' if (x1+y1)%2 else '.'
        else:
            r(c,x,11,2,4,'.'); d={'l':0,'r':1,'c':0}[eyes]; r(c,x+d,12,1,2,'p')
            c[10][x+(0 if x==8 else 1)]='w'; c[11][x+(0 if x==8 else 1)]='w'                                 # frowns
    r(c,11,15,2,2,'p')                               # nose
    for x,y in ((6,17),(4,16),(17,17),(19,16)): c[y][x]='.' if c[y][x]=='w' else 'w'
    if mouth: r(c,9,18,6,3,'.'); r(c,11,18,2,1,'w'); r(c,10,20,4,1,'p')
    else: r(c,9,18,6,1,'.'); r(c,11,18,2,2,'w'); c[19][10]='.'; c[19][13]='.'
    return c
def body(foot,arm):
    c=canvas()
    for y in range(24,39): h=8+(y-24)*3//14; r(c,12-h,y,2*h,1,'g')
    ell(c,12,22.5,9,4,'w',21)                        # ermine
    for x,y in ((5,23),(8,24),(11,25),(15,24),(18,23)): c[y][x]='.'
    r(c,11,26,2,11,'w')
    for y in (28,32,36): c[y][11]='.'
    for y in (37,38): r(c,1,y,22,1,'w')
    for x in (3,8,15,20): c[37][x]='.'
    if arm: r(c,20,21,3,5,'w'); r(c,20,21,3,2,'p'); r(c,2,29,3,3,'p')
    else: r(c,2,29,3,3,'p'); r(c,19,29,3,3,'p')
    a,b={0:(39,39),1:(39,40),2:(40,39)}[foot]
    r(c,4,a,6,42-a-(a-39 if foot==2 else 0),'p'); r(c,14,b,6,42-b,'p')
    return c
def four(name,cs,y0,own):
    S.n[name]=144+len(S.f)
    from sprites import multi
    for c in cs:
        for h in (0,12): S.f.append(multi([''.join(q*2 for q in c[y0+y][h:h+12]) for y in range(21)],name)+[0]); S.c.append(own)
four('KTOP',[head(1,'l',0),head(1,'r',0),head(1,'c',1),head(1,'dizzy',1),head(0,'dizzy',1),head(0,'c',1)],0,7)
four('KBODY',[body(0,0),body(1,0),body(2,0),body(0,1)],21,2)
c=canvas(); crown(c,0,0); S.one('CROWN',[[''.join(z[:12]) for z in c[:9]]],7)
S.one('CHEESE',[["......ggg...","....ggggg...","..ggggg.gg..",".ggggggggg..","ggg.gggggg..","wwwwwwwwww..","gggggg.ggg..","gg.ggggggg.."],["..gggg......","..ggg.gg....","..ggggggg...","..gg.ggggg..","..gggggg.gg.","..wwwwwwwww.","..gg.gggggg.","..gggggg.gg."]],7)
RAT=["............","........gg..",".......gpg..","...ggggggg..","..gggggggwg.",".ggggggggggp",".ggggggggg..","p.ggggggg...","p.g..g.g.g..",".p..........".replace('p','.')]
RAT2=RAT[:8]+["p..g.g..gg..","............"]
S.one('RAT',[RAT,RAT2,flip(RAT),flip(RAT2)],9)
if __name__=='__main__':
    sprites_out(S.f,S.n,'king',12,S.c)
    from PIL import Image                            # the whole king, for the eye
    im=Image.new('RGB',(4*60,2*50),PAL[12])
    for i,(t,b) in enumerate(((0,0),(1,1),(2,3),(3,2),(4,0),(5,1))):
        for q,(fr,dx,dy,own) in enumerate(((144+t*2,0,0,7),(145+t*2,24,0,7),(S.n['KBODY']+b*2,0,21,2),(S.n['KBODY']+1+b*2,24,21,2))):
            f=S.f[fr-144]
            for y in range(21):
                for x in range(24):
                    v=f[y*3+x//8]>>(6-(x%8)//2*2)&3
                    if v: im.putpixel((i%4*60+4+dx+x,i//4*50+4+dy+y),PAL[{1:1,2:own,3:10}[v]])
    im.resize((960,400),0).save('../build/king_look.png')
