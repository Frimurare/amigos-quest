"""Music under water, our own: long notes over chords that ripple like light on the bottom. 8 eighths to a bar, one chord a bar. The cave and the lair have a
darker one. -> build/aquatune.inc, player src/aquatune.asm"""
from music import midi
CH={'F':('F2','F3 A3 C4 E4'),'G':('G2','G3 B3 D4 F4'),'Em':('E2','E3 G3 B3 D4'),'Am':('A2','A3 C4 E4 G4'),'Dm':('D2','D3 F3 A3 E4'),'C':('C2','G3 B3 E4 G4'),'Bb':('A#1','D3 F3 A3 D4'),'Gs':('G1','G3 C4 D4 F4'),
    'dm':('D2','D3 F3 A3 D4'),'bb':('A#1','D3 F3 A#3 D4'),'gm':('G1','D3 G3 A#3 D4'),'a':('A1','C#3 E3 A3 D4'),'eb':('D#2','D#3 G3 A#3 D4'),'f':('F2','C3 F3 A3 C4')}
LIGHT=[('F','A4:3 C5:1 E5:4'),('G','D5:3 B4:1 G4:4'),('Em','G4:2 B4:2 D5:4'),('Am','C5:3 B4:1 A4:4'),('F','A4:3 C5:1 F5:4'),('Dm','E5:3 D5:1 A4:4'),('C','G4:3 B4:1 E5:4'),('C','D5:2 C5:2 G4:4'),
       ('F','r:4 E5:4'),('Em','r:2 D5:2 B4:4'),('Dm','r:4 C5:2 E5:2'),('C','D5:4 G4:4'),('Bb','F5:4 D5:4'),('Am','E5:4 C5:4'),('Dm','D5:3 C5:1 A4:4'),('Gs','G4:6 r:2')]
DARK=[('dm','A3:6 r:2'),('bb','F3:3 A3:1 D4:4'),('gm','D4:3 C4:1 A#3:4'),('a','A3:6 C#4:2'),('dm','D4:3 E4:1 F4:4'),('eb','G4:4 D#4:4'),('gm','D4:3 A#3:1 G3:4'),('a','A3:8')]
B=lambda n,b: n.ljust(8)+'!byte '+','.join(map(str,b))+'\n'
def tune(bars):
    o=[]
    for _,l in bars:
        k=0
        for t in l.split(): n,d=t.split(':'); o+=[255 if n=='r' else midi(n)-24,int(d)]; k+=int(d)
        assert k==8,l
    return o+[254]
if __name__=='__main__':
    names=list(CH); a,b=tune(LIGHT),tune(DARK); o='; made by tools/aquatune.py\n'
    for n,t in (('q_light',a),('q_dark',b)):
        for i in range(0,len(t),16): o+=B(n if i==0 else '',t[i:i+16])
    o+=B('q_bars',[names.index(c) for c,_ in LIGHT]+[names.index(c) for c,_ in DARK])+f'QLIGHT = {len(LIGHT)}\nQDARK = {len(DARK)}\n'
    o+=B('q_root',[midi(CH[n][0])-24+12 if midi(CH[n][0])<24 else midi(CH[n][0])-24 for n in names])
    ch=[[midi(x)-24 for x in CH[n][1].split()] for n in names]
    for i in range(4): o+=B(f'q_c{i}',[c[i] for c in ch])
    al=[v for v in a[::2]+b[::2] if v<200]+[v for c in ch for v in c]+[midi(CH[n][0])-24 for n in names]; assert 0<=min(al) and max(al)<56,(min(al),max(al))
    open('../build/aquatune.inc','w').write(o); print('water music',len(LIGHT),'+',len(DARK),'bars; notes',min(al),'-',max(al))
