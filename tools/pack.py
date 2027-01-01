"""Small LZ packer, best parse. Stream: 0 = end; 1-127 = that many plain bytes follow; 128-191 = copy 2-65 bytes from (next byte + 1) back;
192-255 = copy 3-66 bytes from (next two bytes, low first) back. Unpacker: src/unpack.asm"""
import sys,os
def pack(d):
    n=len(d); INF=1<<30
    best=[None]*n; tab={}
    for i in range(n):                         # longest match near (offset <= 256) and far
        a=b=(0,0)
        k=d[i:i+2]
        for j in reversed(tab.get(k,[])[-400:]):
            o=i-j; L=2
            if o<=256:
                if a[0]<65:
                    while L<65 and i+L<n and d[j+L]==d[i+L]: L+=1
                    if L>a[0]: a=(L,o)
            elif b[0]<66:
                while L<66 and i+L<n and d[j+L]==d[i+L]: L+=1
                if L>b[0]: b=(L,o)
        best[i]=(a,b); tab.setdefault(k,[]).append(i)
    cost=[INF]*(n+1); cost[n]=1; ch=[None]*n
    for i in range(n-1,-1,-1):
        for L in range(1,min(127,n-i)+1):
            c=1+L+cost[i+L]
            if c<cost[i]: cost[i]=c; ch[i]=(0,L)
        (al,ao),(bl,bo)=best[i]
        for L in range(2,al+1):
            c=2+cost[i+L]
            if c<=cost[i]: cost[i]=c; ch[i]=(1,L,ao)
        for L in range(3,bl+1):
            c=3+cost[i+L]
            if c<cost[i]: cost[i]=c; ch[i]=(2,L,bo)
    o=bytearray(); i=0
    while i<n:
        c=ch[i]
        if c[0]==0: o.append(c[1]); o+=d[i:i+c[1]]
        elif c[0]==1: o+=bytes((128+c[1]-2,c[2]-1))
        else: o+=bytes((192+c[1]-3,c[2]&255,c[2]>>8))
        i+=c[1]
    o.append(0); assert unpack(o)==d; return bytes(o)
def unpack(s):
    o=bytearray(); i=0
    while s[i]:
        t=s[i]; i+=1
        if t<128: o+=s[i:i+t]; i+=t; continue
        if t<192: L=t-126; off=s[i]+1; i+=1
        else: L=t-189; off=s[i]|s[i+1]<<8; i+=2
        for _ in range(L): o.append(o[-off])
    return bytes(o)
GROUPS=[(1,2),(3,4,5),(6,7,8,9,10),(11,),(12,13,14),(15,16),(17,),(18,),(19,),(20,21,22),(23,),(24,),(25,),(26,),(27,),(28,),(29,)]; YARD=5; CELL=6; BED=7; LIV=8; OFF=9; AQ=10; ROB=11; NEW={12:'srv',13:'birch',14:'frid',15:'food',16:'king'}; TWO={13:'l25b'}; NAME=lambda g: '123456789abcdefgh'[g-1]; BASE=0x7e00
if __name__=='__main__':
    B='../build/'
    for g,ls in enumerate(GROUPS,1):
        f=[f'l{l}' for l in ls]
        if g==YARD: f+=['l14b','yard','yard_spr']      # the chimney, the program and the sprites, see src/yard.asm
        elif g==CELL: f+=['l15b','cellar','cell_spr','cellar2']   # the drum, src/cellar.asm
        elif g==BED: f+=['l17b','bed','bed_spr','bed2']     # the painting, src/bed.asm
        elif g==LIV: f+=['l18b','liv','liv_spr','paws']     # the moon, src/living.asm
        elif g==AQ: f+=['aqua','aqua_spr','aqua2']     # src/aqua.asm
        elif g==2: f+=['paws']     # src/paws.asm for the garages, place 6
        elif g==3: f+=['doom','paws']     # src/doom.asm for the crab, place 10, src/paws.asm for the pipes, 12
        elif g==4: f+=['dash']     # src/dash.asm for the snow, place 2
        elif g==ROB: f+=['rob','rob_spr','dash']     # src/robot.asm
        elif g in NEW: f+=([TWO[g]] if g in TWO else [])+[NEW[g],NEW[g]+'_spr']+(['paws'] if g in (12,14) else [])
        elif g==OFF: f+=['off','off_spr','paws']     # src/office.asm
        elif sys.argv[1:]==['yard']: continue
        head=b''; body=b''
        for n in f:
            a=BASE+2*len(f)+len(body); head+=bytes((a&255,a>>8)); body+=pack(open(f'{B}{n}.bin','rb').read()) if os.path.exists(f'{B}{n}.bin') else b''
        open(f'{B}g{NAME(g)}.bin','wb').write(head+body); print('group',g,'levels',ls,len(head+body),'bytes')
        assert BASE+len(head+body)<(0xb000 if g in (YARD,CELL,BED,LIV,OFF,AQ,ROB,*NEW) else 0xc800)
    if sys.argv[1:]==['yard']: sys.exit()
    t=open(B+'title.bin','rb').read(); t=t[9000:]+bytes(24)+t[8000:9000]+bytes(24)+t[:8000]          # colours $5800, screen $5c00, bitmap $6000
    p=pack(t); assert len(p)<=0x1400; p=p.ljust(0x1400,b'\0')+open(B+'blues.bin','rb').read(); assert len(p)<=0x1f00; f=pack(open(B+'face_raw.bin','rb').read()); assert len(f)<=0x800; p=p.ljust(0x1f00,b'\0')+f; h=open(B+'help.bin','rb').read(); h=pack(h[9000:]+bytes(24)+h[8000:9000]+bytes(24)+h[:8000]); p=p.ljust(0x2700,b'\0')+h; assert len(p)<0x3f00       # how to play at $a700,      # face for the loading picture at $9f00
    open(B+'ti.bin','wb').write(p); print('title',len(p),'face',len(f))
    import font
    A=' ABCDEFGHIJKLMNOPQRSTUVWXYZ'; T=['LOADING THE KITCHEN','LOADING THE GARAGE','LOADING THE HOT TUB','LOADING THE GARDEN','LOADING THE BACKYARD','LOADING THE BASEMENT','LOADING THE BEDROOM','TO THE LIVING ROOM','LOADING THE OFFICE','THE SHRIMP TANK','LIVING ROOM AT NIGHT','THE SERVER CORNER','THE GIANT BIRCH','THE REFRIGERATOR','THE FOOD CELLAR','THE RAT KING','ALMOST HOME','GOOD NIGHT AMIGO','BACK TO THE START','REST IN PIECES']
    line=lambda n,b:n+' !byte '+','.join(map(str,b))+'\n'
    o='; made by tools/pack.py\n'+line('lf',[v for c in A for v in font.glyph(c)])
    o+=line('t_text',[A.index(c) for t in T for c in t.center(20)])
    o+=line('l_grp',[g for g,ls in enumerate(GROUPS,1) for _ in ls])+line('l_idx',[i*2 for ls in GROUPS for i in range(len(ls))])+line('l_code',[{YARD:8,CELL:6,BED:4,LIV:4,OFF:2,AQ:6,ROB:2,**{k:4 if k in TWO else 2 for k in NEW}}.get(g,0) for g in range(1,len(GROUPS)+1)])
    sec=[(len(open(f'{B}g{NAME(g)}.bin','rb').read())+253)//254 for g in range(1,len(GROUPS)+1)]; sec[0]+=(len(open(B+'sp.bin','rb').read())+253)//254
    o+=line('t_add',[min(255,-(-12*256//x)) for x in sec+[50,54,30]])        # the ending and the game over, built later, between them the title
    o+=line('c_text',[A.index(c) for t in ('INFINITE LIVES ACTIVATED','YOU COWARD') for c in t.center(24)])
    from level import BONE
    o+=line('t_bone',[sum({'.':0,'Y':1,'K':2}[r[c*4+i]]<<(6-2*i) for i in range(4)) for c in range(3) for r in BONE])
    open(B+'loading.inc','w').write(o)
