"""The bedroom: Brahms' lullaby (Wiegenlied op. 49 no. 4, 1868), as a music box in F. 3/4, everything in eighths. -> build/lull.inc, player src/lull.asm"""
from music import midi
CH={'F':('F2',4),'Bb':('A#2',4),'C7':('C2',4)}                      # root, third
C2F=5                                                               # written in C, played in F
BARS=[('F','G4:3 E4:1 E4:2'),('F','G4:4 E4:1 G4:1'),('F','C5:2 B4:3 A4:1'),('F','A4:2 G4:2 D4:1 E4:1'),
      ('C7','F4:2 D4:2 D4:1 E4:1'),('C7','F4:4 D4:1 F4:1'),('C7','B4:1 A4:1 G4:2 B4:2'),('F','C5:4 C4:1 C4:1'),
      ('Bb','C5:4 A4:1 F4:1'),('F','G4:4 E4:1 C4:1'),('C7','F4:2 G4:2 A4:2'),('F','G4:4 C4:1 C4:1'),
      ('Bb','C5:4 A4:1 F4:1'),('F','G4:4 E4:1 C4:1'),('C7','F4:2 E4:2 D4:2'),('F','C4:4 E4:1 E4:1')]     # the last two are the way into the first bar again
B=lambda n,b: n.ljust(8)+'!byte '+','.join(map(str,b))+'\n'
lead=[]
for _,l in BARS:
    k=0
    for t in l.split(): n,d=t.split(':'); lead+=[midi(n)+C2F-24,int(d)]; k+=int(d)
    assert k==6,l
if __name__=='__main__':
    o='; made by tools/lull.py\n'
    for i in range(0,len(lead),16): o+=B('u_lead' if i==0 else '',lead[i:i+16])
    o+=B('',[254])+B('u_root',[midi(CH[c][0])-24 for c,_ in BARS])+f'UBARS = {len(BARS)}\n'
    open('../build/lull.inc','w').write(o); print('lullaby',len(BARS),'bars; notes',min(lead[::2]),'-',max(lead[::2]))
