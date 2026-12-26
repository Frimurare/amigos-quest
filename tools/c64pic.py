"""Pixel canvas (320x200, C64 colour numbers) -> char mode level: charset + screen + colour RAM.
A cell becomes multicolor when its pixels come in equal pairs, otherwise hires (background + one colour 0-7)."""
from PIL import Image
PAL=[(0,0,0),(255,255,255),(129,51,56),(117,206,200),(142,60,151),(86,172,77),(46,44,155),(237,241,113),
     (142,80,41),(85,56,0),(196,108,113),(74,74,74),(123,123,123),(169,255,159),(112,109,235),(178,178,178)]
class Pic:
    def __init__(s,bands,hires_rows=()):           # bands: [(first_row,d021,d022,d023),...]
        s.hr=hires_rows; s.bands=bands; s.p=[[s.regs(y//8)[0]]*320 for y in range(200)]
    def regs(s,row): return [b[1:] for b in s.bands if b[0]<=row][-1]
    def rect(s,x,y,w,h,c):           # hires coordinates; keep x and w even for multicolor
        for j in range(max(0,y),min(200,y+h)):
            for i in range(max(0,x),min(320,x+w)): s.p[j][i]=c
    def box(s,x,y,w,h,line,fill): s.rect(x,y,w,h,line); s.rect(x+2,y+1,w-4,h-2,fill)
    def art(s,x,y,rows,key,wide=2):  # ascii art, one letter = 'wide' hires pixels; '.' = leave
        for j,r in enumerate(rows):
            for i,ch in enumerate(r):
                if ch!='.': s.rect(x+i*wide,y+j,wide,1,key[ch])
    def cell(s,c,r):                 # -> (8 bytes, colour) or None when the colours do not fit
        b,m1,m2=s.regs(r)
        px=[s.p[r*8+j][c*8:c*8+8] for j in range(8)]
        used={v for q in px for v in q}
        pairs=all(q[i]==q[i+1] for q in px for i in(0,2,4,6))
        free=used-{b,m1,m2}
        if used=={b}: return bytes(8),1
        if r not in s.hr and pairs and len(free)<=1 and all(f<8 for f in free):
            f=(list(free) or [1])[0]; k={b:0,m1:1,m2:2}; k.setdefault(f,3)
            return bytes(sum(k[q[i*2]]<<(6-2*i) for i in range(4)) for q in px),8|f
        if len(used-{b})==1 and (r in s.hr or max(used-{b})<8):
            f=list(used-{b})[0]; return bytes(sum((q[i]==f)<<(7-i) for i in range(8)) for q in px),f
    def convert(s,reserved):         # reserved: list of 8-byte chars that get the first numbers
        chars=[bytes(c) for c in reserved]; idx={}
        for i,c in enumerate(chars): idx.setdefault(c,i)
        scr=[];col=[];bad=[]
        for r in range(25):
            for c in range(40):
                z=s.cell(c,r)
                if not z: bad.append((c,r,sorted({v for j in range(8) for v in s.p[r*8+j][c*8:c*8+8]}))); z=(bytes(8),1)
                if z[0] not in idx: idx[z[0]]=len(chars); chars.append(z[0])
                scr.append(idx[z[0]]); col.append(z[1])
        return chars,scr,col,bad
    def image(s):
        im=Image.new('RGB',(320,200)); im.putdata([PAL[v] for r in s.p for v in r]); return im
