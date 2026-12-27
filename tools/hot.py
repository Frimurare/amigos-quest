"""The tune of the sauna: E with a flat second and a sharp third, like hot sand. Same player as the night tune (src/night.asm), but the eighth note gets
shorter as the heat rises. -> build/hot.inc"""
from music import midi
CH={'E':('E2',4),'F':('F2',4),'Am':('A1',3),'Dm':('D2',3)}
SONG=[('E','E4:2 F4:1 G#4:1 A4:2 G#4:2','G#3 B3'),('E','F4:2 E4:2 E4:4','B3 G#3'),('F','A4:2 C5:2 B4:1 A4:1 G#4:2','A3 C4'),('E','G#4:1 F4:1 E4:6','B3 G#3'),
      ('Am','C5:3 B4:1 A4:2 E4:2','A3 C4'),('F','A4:2 G#4:2 F4:4','C4 A3'),('Dm','D4:2 F4:2 A4:2 G#4:2','A3 F3'),('E','E4:6 R:2','G#3 E3')]
B=lambda n,b: n.ljust(8)+'!byte '+','.join(map(str,b))+'\n'
lead=[]
for _,l,_ in SONG:
    k=0
    for t in l.split(): n,d=t.split(':'); lead+=[255 if n=='R' else midi(n)-24,int(d)]; k+=int(d)
    assert k==8,l
o='; made by tools/hot.py\n'
for i in range(0,len(lead),16): o+=B('n_lead' if i==0 else '',lead[i:i+16])
o+=B('',[254])+B('n_root',[midi(CH[c][0])-24 for c,_,_ in SONG])+B('n_third',[CH[c][1] for c,_,_ in SONG])
o+=B('n_pad',[midi(x)-24 for *_,p in SONG for x in p.split()])+f'NBARS = {len(SONG)}\n'
open('../build/hot.inc','w').write(o); print('sauna tune',len(SONG),'bars')
