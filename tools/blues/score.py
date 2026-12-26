from q import *
from collections import Counter
ph=.199-.012; T0=ph+P; BARS=72
def slot(s):                       # half beats: on the beat or the swung second half
    x=(s-T0)/P; b=int(np.floor(x+.2)); return b*2+(x-b>.26)
def pick(notes,lo,hi,up):
    g={}
    for s,e,m,v in notes:
        if lo<=m<=hi and v>=32: g.setdefault(slot(s),[]).append((v+up*(m-lo),m,e-s,s))
    o=[None]*(BARS*8); 
    for i,c in g.items():
        if 0<=i<len(o): o[i]=max(c)
    return o
L=pick(t,55,84,2.0); B=pick(b,28,53,-.6)
CH={'Am':(9,0,4),'F':(5,9,0),'Dm':(2,5,9),'E':(4,8,11),'C':(0,4,7),'G':(7,11,2),'D':(2,6,9)}
chords=[]
for bar in range(BARS):
    c=np.zeros(12); a,z=T0+bar*4*P,T0+(bar+1)*4*P
    for r,w in((b,2.),(t,1.)):
        for s,e,m,v in r:
            d=min(e,z)-max(s,a)
            if d>0: c[m%12]+=d*v*w
    for s,e,m,v in b:
        if abs(s-a)<.09: c[m%12]+=60
    sc={k:c[list(x)].sum()+.6*c[x[0]]-.5*np.delete(c,list(x)).sum() for k,x in CH.items()}
    chords.append(max(sc,key=sc.get))
A=np.load('beats.npy'); n=len(A)
drum=[]
for bar in range(BARS):
    k=[A[1+bar*4+i] if 1+bar*4+i<n else np.zeros(3) for i in range(4)]
    drum.append(''.join('S' if x[1]>.45 and i==2 else 'K' if x[0]>.4 else 'S' if x[1]>.6 else 'h' if x[2]>.25 else '.' for i,x in enumerate(k)))
if __name__=='__main__':
    for bar in range(BARS):
        q=lambda o:' '.join(f'{nm(x[1]) if x else ".":3}' for x in o[bar*8:bar*8+8])
        print(f'{bar:2} {chords[bar]:3} {drum[bar]}  {q(L)} | {q(B)}')
