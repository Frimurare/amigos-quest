"""The moon: the beginning of An der schoenen blauen Donau by Johann Strauss (op. 314, 1867). 3/4, everything in eighths, 16 bars = the time on the moon. -> build/waltz.inc, player src/waltz.asm"""
from music import midi
UP=-5                                                               # written in C, played in G: the high answers fit in the note table
CH={'C':'C3','G7':'G2','D7':'D3','F':'F2'}
BARS=[('C','C4:2 E4:2 G4:2'),('C','G4:2 G5:2 G5:2'),('C','r:2 E5:2 C4:2'),('C','C4:2 E4:2 G4:2'),
      ('G7','G4:2 G5:2 G5:2'),('G7','r:2 F5:2 B3:2'),('G7','B3:2 D4:2 A4:2'),('G7','A4:2 A5:2 A5:2'),
      ('G7','r:2 F5:2 B3:2'),('G7','B3:2 D4:2 A4:2'),('C','A4:2 A5:2 A5:2'),('C','r:2 E5:2 C4:2'),
      ('C','C4:2 E4:2 G4:2'),('C','C5:4 E4:2'),('G7','D4:2 A4:2 G4:2'),('C','C5:4 C4:2')]
B=lambda n,b: n.ljust(8)+'!byte '+','.join(map(str,b))+'\n'
lead=[midi('C4')+UP-24,2]                                           # the upbeat; the player starts on the last quarter of the last bar
for _,l in BARS:
    k=0
    for t in l.split(): n,d=t.split(':'); lead+=[255 if n=='r' else midi(n)+UP-24,int(d)]; k+=int(d)
    assert k==6,l
if __name__=='__main__':
    o='; made by tools/waltz.py\n'
    for i in range(0,len(lead),16): o+=B('w_lead' if i==0 else '',lead[i:i+16])
    o+=B('',[254])+B('w_root',[midi(CH[c])+UP-24 for c,_ in BARS])+f'WBARS = {len(BARS)}\n'
    n=[v for v in lead[::2] if v<200]; assert 0<=min(n) and max(n)<56
    open('../build/waltz.inc','w').write(o); print('waltz',len(BARS),'bars; notes',min(n),'-',max(n))
