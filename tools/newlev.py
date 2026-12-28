"""What the last levels share: the cells the programs put in, as numbered blocks for `block` in src/vlib.asm; the sprites and a sheet of them."""
from level import *
from c64pic import Pic,PAL
from bed import snap
B2='../build/'
def grab(bands,w,h,draw,row=4):                      # draw(p) on a clean canvas of w x h cells -> cells
    p=Pic([(0,)+tuple(bands)]); draw(p); return snap(p,0,0,w,h)
def write_tiles(L,dims,path,extra=''):               # dims: {name: (w, h)}
    o='; made by tools/newlev.py\n'; n=list(L.tnum); by=lambda lab,v: ''.join((lab if i==0 else '').ljust(8)+'!byte '+','.join(map(str,v[i:i+20]))+'\n' for i in range(0,len(v),20))
    for i,k in enumerate(n):
        c,q=L.tnum[k]; w,h=dims.get(k,(1,1)); assert len(c)%(w*h)==0,(k,len(c),w,h); o+=f'T_{k} = {i}\n'+by(f't{i}_c',c)+by(f't{i}_k',q)
    for lab,f in (('tb_cl','<t%d_c'),('tb_ch','>t%d_c'),('tb_kl','<t%d_k'),('tb_kh','>t%d_k')): o+=lab.ljust(8)+'!byte '+','.join(f%i for i in range(len(n)))+'\n'
    o+=by('tb_w',[dims.get(k,(1,1))[0] for k in n])+by('tb_h',[dims.get(k,(1,1))[1] for k in n]); open(path,'w').write(o+extra)
def sprites_out(FR,NAMES,name,ground,colours,nmax=36):    # frames, labels, a sheet: pairs black + coloured, colours[frame] = own colour or None for a black layer
    from pack import pack
    assert len(FR)<=nmax and all(len(f)==64 for f in FR),(len(FR),[len(f) for f in FR])
    b=b''.join(bytes(f) for f in FR); open(f'{B2}{name}_spr.bin','wb').write(b); print(name,'sprites',len(FR),'frames, packed',len(pack(b)))
    open(f'{B2}{name}_frames.inc','w').write(''.join(f'F_{k} = {v}\n' for k,v in NAMES.items()))
    from PIL import Image
    im=Image.new('RGB',(12*26,(len(FR)//12+1)*23),PAL[ground]); k=0
    def dr(fr,x,y,own):
        for r in range(21):
            for i in range(24):
                v=fr[r*3+i//8]; c=(0 if v>>(7-i%8)&1 else None) if own is None else {0:None,1:1,2:own,3:10}[v>>(6-(i%8)//2*2)&3]
                if c is not None: im.putpixel((x+i,y+r),PAL[c])
    i=0
    while i<len(FR):
        x,y=k%12*26,k//12*23
        if colours[i] is None and i+1<len(FR) and colours[i+1] is not None: dr(FR[i+1],x,y,colours[i+1]); dr(FR[i],x,y,None); i+=2
        else: dr(FR[i],x,y,colours[i]); i+=1
        k+=1
    im.resize((im.width*4,im.height*4),0).save(f'{B2}{name}_spr.png')
class Sheet:
    def __init__(s): s.f=[]; s.n={}; s.c=[]
    def two(s,name,rows_list,own):                   # drawings with # as black: two sprites each
        from sprites import black,multi,norm,edge
        s.n[name]=144+len(s.f)
        for r in rows_list: r=bottom(r); s.f+=[black(r)+[0],multi(r,name)+[0]]; s.c+=[None,own]
    def one(s,name,rows_list,own):                   # double pixels, coloured only
        from sprites import multi
        s.n[name]=144+len(s.f)
        for r in rows_list: r=bottom([''.join(c*2 for c in z) for z in r],r); s.f.append(multi(r,name)+[0]); s.c.append(own)
def bottom(rows,_=None): rows=[z.ljust(24,'.')[:24] for z in rows]; assert len(rows)<=21,len(rows); return ['.'*24]*(21-len(rows))+rows
def flip(rows): return [z[::-1] for z in rows]
