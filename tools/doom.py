"""The Claws of Fate, for the crab: a dark choir over deep drums, C minor, first grand, then hushed, then at full voice. Made for the game, nothing borrowed. 4/4, a step = an eighth.
Voice 1 the choir, 2 the drums and the bass, 3 the second choir (gives way to sound effects) -> build/doom.inc, for src/doom.asm"""
from stroll import notes as N,steps,head
INS=[(0x4a,0xc9,0x21,8),(0x18,0x58,0x41,6),(0x08,0x28,0x41,8),(0x4a,0xa9,0x41,4),(0x0a,0x00,0x81,8)]     # ad, sr, wave, pulse: 0 choir, 1 whispers, 2 kettle drum, 3 second choir, 4 thunder
TEMPO=9
g1='C5:6 D5:2 | Eb5:6 D5:2 | C5:4 G4:4 | Ab4:4 G4:4'; g3='Eb4:6 F4:2 | G4:6 F4:2 | Eb4:4 Eb4:4 | C4:4 B3:4'
c='G4:2 Eb4:2 C4:2 G3:2 | Ab3:2 C4:2 B3:4 | C4:2 Eb4:2 G4:2 Ab4:2 | G4:4 F4:2 D4:2 | Eb4:2 C4:2 Ab3:2 Eb4:2 | F4:2 D4:2 B3:4 | C4:2 Eb4:2 D4:2 F4:2 | Eb4:2 D4:2 C4:4'
h='Eb4:4 C4:4 | C4:4 D4:4 | Eb4:4 C4:4 | B3:4 B3:4 | C4:4 C4:4 | Ab3:4 D4:4 | Eb4:4 B3:4 | G3:2 B3:2 Eb4:4'
b='Ab4:4 C5:4 | Eb5:6 Db5:2 | C5:4 Ab4:4 | Bb4:8 | B4:4 D5:4 | F5:6 Eb5:2 | D5:4 B4:4 | G5:8'; bh='Eb4:4 Ab4:4 | Ab4:6 F4:2 | Eb4:4 Eb4:4 | G4:8 | G4:4 B4:4 | Ab4:6 C5:2 | B4:4 G4:4 | B4:8'
G='C2 C2 C2 G1 Ab1 C2 F1 G1'; Cs='C2 C2 Ab1 G1 C2 Ab1 G1 G1 Ab1 Ab1 F1 G1 C2 G1 C2 C2'; B='Ab1 Ab1 Db2 Db2 Ab1 Ab1 Eb2 Eb2 G1 G1 F1 F1 G1 G1 G1 G1'
slow=lambda s: ' '.join(f'{n}:3 {n}:1' for n in s.split()); run=lambda s: ' '.join(f'{n}:2 {n}:1 {n}:1' for n in s.split())
V=[N('@0 '+g1)+N('@1 '+c)+N('@0 '+c,12)+N(b)+N(g1),N('@2 '+slow(G)+' '+slow(Cs)+' '+run(Cs)+' '+run(B)+' '+run(G)),
   N('@3 '+g3)+N('@4 '+'C2:8 '*8)+N('@3 '+h,12)+N(bh)+N(g3)]
if __name__=='__main__':
    n=[steps(v) for v in V]; assert len(set(n))==1 and n[0]==32*8,n
    f=lambda b:','.join(map(str,b)); o='; made by tools/doom.py\n'+head('p_song',TEMPO,INS)
    for i,v in enumerate(V):
        v=v+[254]
        for k in range(0,len(v),20): o+=(f'tr{i}' if k==0 else '').ljust(8)+'!byte '+f(v[k:k+20])+'\n'
    open('../build/doom.inc','w').write(o); print('The Claws of Fate',n[0]//8,'bars',sum(map(len,V)),'bytes',n[0]*TEMPO/50,'s')
