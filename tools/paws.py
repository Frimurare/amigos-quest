"""Paws in the Dark, for the garages, the office, the server corner and the refrigerator: the bass has the tune, creeping, A minor. Made for the game. 4/4, a step = an eighth.
Voice 1 doubles the bass or answers it, 2 the bass, 3 plucked chords (give way to sound effects) -> build/paws.inc, for src/paws.asm; the same instruments format as tools/stroll.py"""
from stroll import notes,steps,head
INS=[(0x09,0x58,0x21,8),(0x09,0x48,0x41,8),(0x49,0xa9,0x11,8),(0x06,0x00,0x41,3)]     # ad, sr, wave, pulse: 0 the big bass, 1 reed, 2 flute, 3 pluck
TEMPO=12
a='A2:2 E3:1 D#3:1 E3:2 C3:2 | B2:2 D3:1 C#3:1 D3:2 G#2:2 | A2:1 B2:1 C3:1 D3:1 E3:1 F3:1 E3:2 | D#3:1 E3:1 F3:1 D#3:1 E3:2 r:2 | A2:2 E3:1 D#3:1 E3:2 C3:2 | B2:2 D3:1 C#3:1 D3:2 B2:2 | C3:1 D3:1 E3:1 G#3:1 B3:2 G#3:2 | A3:2 E3:2 A2:2 r:2'
b='D3:2 A3:1 G#3:1 A3:2 F3:2 | C3:2 G3:1 F#3:1 G3:2 E3:2 | D3:1 E3:1 F3:1 G3:1 A3:1 A#3:1 A3:2 | G#3:1 A3:1 A#3:1 G#3:1 A3:2 r:2 | D3:2 A3:1 G#3:1 A3:2 F3:2 | C3:2 G3:1 F#3:1 G3:2 E3:2 | B2:1 D3:1 E3:1 G#3:1 B3:1 D4:1 B3:2 | E3:2 F3:1 D#3:1 E3:2 r:2'
hi='F4:6 A4:2 | G4:6 E4:2 | F4:4 A4:4 | C#5:2 A4:6 | D5:6 A4:2 | C5:4 G4:4 | G#4:4 B4:4 | E5:6 r:2'
um='A1:4 E2:4 | E2:4 B1:4 | A1:4 E2:4 | B1:4 E2:4 | A1:4 E2:4 | E2:4 B1:4 | E2:4 B1:4 | A1:2 E2:2 A1:2 r:2'
pa='C4:4 E4:4 | D4:4 G#3:4 | C4:4 E4:4 | B3:4 G#3:4 | C4:4 E4:4 | D4:4 G#3:4 | D4:4 B3:4 | C4:4 C4:4'
pb='F4:4 D4:4 | E4:4 C4:4 | F4:4 D4:4 | E4:4 C#4:4 | F4:4 D4:4 | E4:4 C4:4 | D4:4 G#3:4 | G#3:4 B3:4'
N=notes
V=[N('@0 '+a,-12)+N('@1 '+a,12)+N('@2 '+hi)+N('@1 '+a,12),N('@0 '+a)+N(a)+N(b)+N(um),N('@3 r:2 '+' | '.join((pa,pa,pb,pa)))]
V[2][-1]-=2
if __name__=='__main__':
    n=[steps(v) for v in V]; assert len(set(n))==1 and n[0]==32*8,n
    f=lambda b:','.join(map(str,b)); o='; made by tools/paws.py\n'+head('p_song',TEMPO,INS)
    for i,v in enumerate(V):
        v=v+[254]
        for k in range(0,len(v),20): o+=(f'tr{i}' if k==0 else '').ljust(8)+'!byte '+f(v[k:k+20])+'\n'
    open('../build/paws.inc','w').write(o); print('Paws in the Dark',n[0]//8,'bars',sum(map(len,V)),'bytes',n[0]*TEMPO/50,'s')
