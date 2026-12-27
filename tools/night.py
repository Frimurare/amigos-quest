"""The night tune of the backyard: slow, D minor, dark but cosy. 4/4, an eighth note = 22 frames (68 beats a minute), 16 bars.
Voice 1 a soft melody, 2 a plucked chord in eighths, 3 long low notes (gives way to sound effects). -> build/night.inc"""
from music import midi
CH={'Dm':('D2',3),'Bb':('A#1',4),'F':('F2',4),'C':('C2',4),'Gm':('G1',3),'A7':('A1',4)}       # root, third
SONG=[('Dm','A4:3 F4:1 D4:4','A3 F3'),('Bb','D4:2 F4:1 G4:1 A4:4','F3 D3'),('F','C5:3 A4:1 F4:4','A3 C4'),('C','E4:2 G4:2 E4:4','G3 C4'),
      ('Gm','D4:1 G4:1 A#4:2 A4:2 G4:2','A#3 D4'),('Dm','F4:3 E4:1 D4:4','A3 F3'),('Bb','D4:2 F4:2 A#4:2 A4:2','F3 D4'),('A7','A4:3 G4:1 E4:2 C#4:2','G3 E3'),
      ('Dm','D5:3 C5:1 A4:4','F3 A3'),('F','C5:3 A#4:1 A4:2 F4:2','A3 C4'),('Gm','A#4:3 A4:1 G4:2 D4:2','D4 A#3'),('Bb','F4:2 G4:2 A4:2 A#4:2','F3 D4'),
      ('Dm','A4:6 F4:2','F3 A3'),('A7','G4:2 F4:1 E4:1 C#4:4','E3 G3'),('Dm','D4:8','F3 A3'),('Dm','R:4 A3:2 C#4:2','D3 G3')]
B=lambda n,b: n.ljust(8)+'!byte '+','.join(map(str,b))+'\n'
lead=[]
for _,l,_ in SONG:
    k=0
    for t in l.split(): n,d=t.split(':'); lead+=[255 if n=='R' else midi(n)-24,int(d)]; k+=int(d)
    assert k==8,l
o='; made by tools/night.py\n'
for i in range(0,len(lead),16): o+=B('n_lead' if i==0 else '',lead[i:i+16])
o+=B('',[254])
o+=B('n_root',[midi(CH[c][0])-24 for c,_,_ in SONG])+B('n_third',[CH[c][1] for c,_,_ in SONG])
o+=B('n_pad',[midi(x)-24 for *_,p in SONG for x in p.split()])+f'NBARS = {len(SONG)}\n'
open('../build/night.inc','w').write(o); print('night tune',len(SONG),'bars',len(lead),'lead bytes')
