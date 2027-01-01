"""Doggy Dash by manvarg, arranged for three SID voices. 32 bars, 1/16 note = 5 PAL frames (150 bpm).
Voice 1 lead, voice 2 bass, voice 3 drums + chord arpeggio (gives way to sound effects)."""
NN={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def midi(n):
    s=NN[n[0]]; i=1
    while n[i] in '#b': s+=1 if n[i]=='#' else -1; i+=1
    return 12*(int(n[i:])+1)+s
CH={'Em':('E2',['E4','G4','B4']),'Bm':('B1',['D4','F#4','B4']),'C':('C2',['E4','G4','C5']),'G':('G1',['D4','G4','B4']),
    'D':('D2',['D4','F#4','A4']),'B':('B1',['D#4','F#4','B4']),'Am':('A1',['E4','A4','C5'])}
HOOK='E5:3 E5:3 E5:2 B5:3 A5:3 G5:2'
SONG=[  # chord, lead, drum pattern
 ('Em','E5:3 E5:3 E5:2 B5:3 B5:3 G5:2',0),('Em','E5:2 B4:2 B4:2 G5:2 B5:2 A5:2 F#5:2 G5:2',0),('Bm','F#5:3 D5:3 D5:2 D5:2 C#5:1 B4:5',0),('Bm','B4:2 B4:2 D5:2 B4:2 B5:2 B4:2 F#5:2 D5:2',0),
 ('C','E5:3 C5:3 E5:2 G4:4 D5:1 G5:1 E5:2',0),('G','D5:3 B4:3 D5:2 G4:4 A4:2 B4:2',0),('D','A4:5 A4:3 A4:2 G4:2 F#4:2 G4:2',0),('B','F#4:2 B4:2 D#5:2 F#5:1 D#5:1 B4:1 F#5:1 D#5:2 F#5:1 D#5:1 B4:2',1),
 ('Em','G5:2 G5:2 B5:2 A5:1 G5:1 G5:2 G5:2 B5:2 G5:2',0),('Em','G5:2 G5:2 B5:2 A5:1 G5:1 B5:2 G5:2 A5:2 G5:2',0),('Bm','F#5:2 D5:2 F#5:2 E5:1 F#5:1 F#5:2 D5:2 D5:2 D5:2',0),('Bm','F#5:2 D5:2 D5:2 E5:1 F#5:1 F#5:2 D5:1 F#5:1 F#5:2 D5:2',0),
 ('C','E5:2 E5:2 E5:2 D5:1 E5:1 E5:2 E5:2 C6:2 E5:2',0),('G','D5:3 D5:3 D5:2 G5:2 D5:2 D5:2 C#5:1 C5:1',0),('Am','C5:5 C5:1 C5:2 E5:6 E5:1 G5:1',0),('B','F#5:6 D#5:6 B4:4',1),
 ('Em','R:2 G4:2 F#4:1 E4:1 G4:2 B3:2 G4:2 F#4:2 G4:2',0),('Em','B3:2 G4:2 F#4:2 G4:2 B3:2 G4:2 A4:2 B4:2',0),('C','C4:2 E4:2 F#4:1 C4:1 E4:2 C4:2 E4:2 F#4:2 E4:2',0),('C','C4:2 E4:2 F#4:2 E4:2 C4:2 E4:2 A4:2 F#4:2',0),
 ('Em','B3:2 G4:2 F#4:2 G4:2 B3:2 G4:2 F#4:2 G4:2',0),('Em','B3:2 G4:2 F#4:2 G4:2 B3:2 G4:2 A4:2 B4:2',0),('C','C4:2 E4:2 F#4:1 C4:1 E4:2 C4:2 G4:2 F#4:2 E4:2',0),('D','R:2 D4:1 F#4:1 A4:1 D4:1 F#4:1 D5:1 A4:1 D5:1 F#5:1 D5:1 A4:1 F#5:1 D6:1 A4:1',2),
 ('Em',HOOK,0),('Em',HOOK,0),('Bm','F#5:3 D5:3 D5:2 D5:2 C#5:1 B4:5',0),('Bm','B4:2 B4:2 D5:2 D5:2 F#5:2 D5:1 F#5:1 D5:2 F#5:1 B5:1',0),
 ('C','E5:3 C5:3 E5:2 G5:3 F#5:3 E5:2',0),('C','E5:3 C5:3 C5:2 C5:3 D5:3 E5:2',0),('G','D5:3 B4:4 D5:3 C5:2 B4:4',0),('D','F#5:7 D5:7 D5:2',1)]
# drums: 0 none (chord only), 1 kick, 2 snare, 3 hat.  bass: 0 rest, 1 root, 2 octave, 3 fifth
DRUM=[[1,0,3,0,2,0,3,0,1,0,3,0,2,0,3,0],[1,0,3,0,2,0,3,0,1,0,3,2,2,0,2,2],[1,0,0,0,0,0,0,0,1,0,0,0,2,0,2,2]]
BASS=[1,1,2,1,0,2,1,1,1,1,2,1,0,1,2,1]
def lead(s):
    o=[]
    for t in s.split():
        n,d=t.split(':'); o.append((None if n=='R' else midi(n),int(d)))
    assert sum(d for _,d in o)==16,s
    return o
if __name__=='__main__':
    names=list(CH)
    line=lambda n,b:''.join(f'{n if i==0 else "":8}!byte '+','.join(map(str,b[i:i+16]))+'\n' for i in range(0,len(b),16))
    f=[round(440*2**((m-69)/12)*16777216/985248) for m in range(24,96)]     # note 0 = C1
    L=[]
    for c,s,d in SONG: 
        for m,n in lead(s): L+=[255 if m is None else m-24,n]
    open('../build/freq.inc','w').write('; made by tools/music.py\n'+line('nlo',[x&255 for x in f])+line('nhi',[x>>8 for x in f]))
    o='; made by tools/music.py\n'
    o+=line('m_lead',L+[254])+line('m_chord',[names.index(c) for c,_,_ in SONG])+line('m_fill',[d*16 for *_,d in SONG])
    o+=line('c_root',[midi(CH[n][0])-24 for n in names])
    for k in range(3): o+=line(f'c_n{k}',[midi(CH[n][1][k])-24 for n in names])
    o+=line('m_drum',sum(DRUM,[]))+line('m_bass',BASS)+line('b_add',[0,0,12,7])+f'BARS = {len(SONG)}\n'
    open('../build/music.inc','w').write(o); print(len(L),'lead bytes',len(SONG),'bars')
