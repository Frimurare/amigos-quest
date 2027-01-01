"""Amigo's Stroll, the usual tune of the levels: bouncy, in G major, a dog on tiptoe. Made for the game. 12/8, a step = a third of a beat, for src/tracks.asm with TR_INS.
Voice 1 the melody, 2 a plucked bass, 3 plucked chords (give way to sound effects) -> build/stroll.inc, build/freq.inc (the notes, also for the other tunes)"""
from music import midi
INS=[(0x09,0x48,0x41,8),(0x38,0xa8,0x11,8),(0x08,0x00,0x41,6),(0x07,0x00,0x41,3)]     # ad, sr, wave, pulse: 0 reed, 1 flute, 2 bass, 3 pluck
TEMPO=8                                                   # frames of a step: 125 beats a minute
def notes(s,t=0):
    o=[]
    for z in s.split():
        if z=='|': continue
        if z[0]=='@': o+=[253,int(z[1:])]; continue
        n,d=z.split(':'); m=255 if n=='r' else midi(n)+t-24; assert m==255 or 0<=m<72,z; o+=[m,int(d)]
    return o
def head(name,tempo,ins):                                  # pointers, tempo, five instruments: s_head in src/tunes.asm
    ins=(ins+[(0,0,0,0)]*5)[:5]; o=f'{name} !byte <tr0,<tr1,<tr2,>tr0,>tr1,>tr2,{tempo}\n'
    for k in range(4): o+='        !byte '+','.join(str(q[k]) for q in ins)+'\n'
    return o
def steps(v): return sum(d for n,d in zip(v[::2],v[1::2]) if n!=253)
a='@0 G4:2 B4:1 D5:3 E5:2 D5:1 B4:3 | G4:2 B4:1 E5:3 D5:6 | C5:2 E5:1 G5:3 F#5:2 E5:1 C5:3 | A4:2 B4:1 C5:2 A4:1 F#4:3 r:3 | G4:2 B4:1 D5:3 E5:2 D5:1 B4:3 | G#4:2 B4:1 D5:3 E5:6'
e1=' | C5:2 B4:1 A4:3 E5:2 D5:1 C5:3 | B4:2 A#4:1 A4:2 D5:1 A4:3 r:3'
e2=' | C5:2 B4:1 A4:2 C5:1 B4:2 A4:1 F#4:3 | G4:3 D5:2 C#5:1 D5:3 G5:3'
b='@1 E5:6 C5:3 E5:3 | D#5:6 C5:3 D#5:3 | D5:6 B4:3 D5:3 | D5:3 B4:3 G#4:6 | C5:6 A4:3 C5:3 | C#5:6 A4:3 C#5:3 | @0 D5:2 C#5:1 D5:2 E5:1 F#5:2 E5:1 D5:2 C5:1 | A4:3 r:3 D5:2 C#5:1 C5:3'
e3=' | C5:2 B4:1 A4:2 C5:1 B4:2 A4:1 F#4:3 | G4:3 G5:3 G4:3 r:3'
CH={'G':('G2','D2','B3','D4'),'Em':('E2','B2','G3','B3'),'C':('C3','G2','E4','C4'),'D':('D2','A2','F#3','C4'),'E7':('E2','B2','G#3','D4'),'Am':('A2','E2','C4','E4'),
    'Cm':('C3','G2','D#4','C4'),'A7':('A2','E2','C#4','G3'),'AD':('A2','D2','C4','F#3'),'GB':('B2','G2','D4','G3'),'GE':('G2','G2','B3','B3')}
A1='G Em C D G E7 Am D'.split(); A2='G Em C D G E7 AD GE'.split(); B='C Cm GB E7 Am A7 D D'.split()
bass=' | '.join(f'{CH[c][0]}:6 {CH[c][1]}:6' for c in A1+A2+B+A2)
pl=' | '.join(f'{CH[c][2]}:6 {CH[c][3]}:6' for c in A1+A2+B+A2)
V=[notes(a+e1+' | '+a+e2+' | '+b+' | '+a+e3),notes('@2 '+bass),notes('@3 r:3 '+pl)]
V[2][-1]-=3                                               # the plucks come between the steps of the bass
if __name__=='__main__':
    n=[steps(v) for v in V]; assert len(set(n))==1 and n[0]==32*12,n
    f=lambda b:','.join(map(str,b)); o='; made by tools/stroll.py\n'
    for i,v in enumerate(V):
        v=v+[254]
        for k in range(0,len(v),20): o+=(f'tr{i}' if k==0 else '').ljust(8)+'!byte '+f(v[k:k+20])+'\n'
    o+=head('s_stroll',TEMPO,INS)
    open('../build/stroll.inc','w').write(o); print("Amigo's Stroll",n[0]//12,'bars',sum(map(len,V)),'bytes',n[0]*TEMPO/50,'s')
