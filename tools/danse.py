"""Danse macabre, Camille Saint-Saens, op. 40 (1874), out of copyright: the violin that calls the dead, the first theme (the xylophone of the bones) and the second (the violin).
Own setting for three voices, for src/tracks.asm with TR_INS -> build/tune_danse.inc. 3/4, a step = an eighth. '@n' = instrument n"""
from music import midi
INS=[(0x07,0x00,0x41,8),(0x06,0x00,0x11,8),(0x48,0xa8,0x21,8),(0x05,0x00,0x41,2),(0x08,0x00,0x11,8),(0x28,0x98,0x41,4)]      # ad, sr, wave, pulse: 0 bone, 1 soft bone, 2 violin, 3 pluck, 4 bass, 5 viola
def notes(s,t=0):
    o=[]
    for z in s.split():
        if z=='|': continue
        if z[0]=='@': o+=[253,int(z[1:])]; continue
        n,d=z.split(':'); m=255 if n=='r' else midi(n)+t-24; assert m==255 or 0<=m<72,z; o+=[m,int(d)]
    return o
def steps(v): return sum(d for n,d in zip(v[::2],v[1::2]) if n!=253)
# the call: a fifth that is too small
i0='@2 Eb5:4 Eb5:2 | A4:4 A4:2 | Eb5:1 Eb5:1 Eb5:2 A4:2 | Eb5:1 Eb5:1 Eb5:2 A4:2 | Eb5:2 A4:2 Eb5:2 | A4:2 Eb5:2 D5:2'
i1='@5 A4:4 A4:2 | D4:4 D4:2 | A4:1 A4:1 A4:2 D4:2 | A4:1 A4:1 A4:2 D4:2 | A4:2 D4:2 A4:2 | D4:2 A4:2 F#4:2'
i2='@4 D2:6 | D2:6 | D2:6 | D2:6 | D2:6 | D2:2 A2:2 D2:2'
# the bones
a1=' | Bb4:2 A4:1 Bb4:1 A4:1 Bb4:1 | A4:1 G4:1 G4:1 Bb4:1 G4:1 A4:1 | Bb4:2 A4:1 Bb4:1 G4:1 Bb4:1 | Ab4:2 Ab4:1 C5:1 Ab4:1 Bb4:1 | C5:2 Bb4:1 C5:1 Ab4:1 C5:1 | Bb4:1 Ab4:1 Ab4:1 C5:1 Ab4:1 Bb4:1 | C5:2 Ab4:1 C5:1 Bb4:1 Ab4:1'
a='@0 G5:2 G4:1 Bb4:1 G4:1 A4:1'+a1+' | G4:2 G4:1 Bb4:1 G4:1 A4:1'+a1
gm='r:2 Bb3:2 G3:2'; fm='r:2 C4:2 Ab3:2'
ah=' | '.join(['@3 '+gm]+[gm]*3+[fm]*4+[gm]*4+[fm]*4); ab=' | '.join(['@4 G2:2 D3:2 r:2']+['G2:2 D3:2 r:2']*3+['F2:2 Eb3:2 r:2']*4+['G2:2 D3:2 r:2']*4+['F2:2 C3:2 r:2']*4)
# the violin
b='@2 G4:4 D4:2 | G4:4 G4:2 | F4:4 F4:2 | E4:4 E4:2 | Eb4:4 Eb4:2 | D4:2 E4:2 G4:2 | F#4:2 E4:2 D4:2 | E4:4 E4:2 | F#4:4 D4:2 | G4:4 G4:2 | F4:4 F4:2 | E4:4 E4:2 | Eb4:4 Eb4:2 | D4:2 G4:2 Bb4:2 | A4:2 F#4:2 D4:2 | F#4:4 E4:2'
c=lambda x,y: f'r:2 {x}:2 {y}:2'
bh=' | '.join(['@3 '+c('D4','Bb3'),c('D4','Bb3'),c('D4','Bb3'),c('Bb3','G3'),c('Bb3','G3'),c('Bb3','G3'),c('A3','F#3'),c('A3','C#4'),c('A3','F#3'),c('D4','Bb3'),c('D4','Bb3'),c('Bb3','G3'),c('Bb3','G3'),c('Bb3','G3'),c('A3','F#3'),c('A3','C#4')])
bb=' | '.join(f'{n}:4 r:2' for n in 'G2 G2 G2 G2 G2 G2 A2 A2 D2 G2 G2 G2 G2 G2 A2 A2'.split())
N=notes; up=N(a,12)
V=[N(i0)+N(a)+N(b,12)+up+N(b,12)+N('D5:2 r:4'),N(i1)+N(ah)+N(bh)+N(ah)+N(bh)+N('F#3:2 r:4'),N(i2)+N(ab)+N(bb)+N(ab)+N(bb)+N('D2:2 r:4')]
if __name__=='__main__':
    n=[steps(v) for v in V]; assert len(set(n))==1 and n[0]%6==0,n
    f=lambda b:','.join(map(str,b)); o='; made by tools/danse.py\n'
    for i,v in enumerate(V):
        v=v+[254]
        for k in range(0,len(v),20): o+=(f'tr{i}' if k==0 else '').ljust(8)+'!byte '+f(v[k:k+20])+'\n'
    o+='tr_lo   !byte <tr0,<tr1,<tr2\ntr_hi   !byte >tr0,>tr1,>tr2\n'
    for l in ('t_ad','t_sr','t_wave','t_pw'): o+=l.ljust(8)+'!byte 0,0,0\n'
    for k,l in enumerate(('i_ad','i_sr','i_wave','i_pw')): o+=l.ljust(8)+'!byte '+f([q[k] for q in INS])+'\n'
    open('../build/tune_danse.inc','w').write(o); print('Danse macabre',n[0]//6,'bars',sum(map(len,V)),'bytes',n[0]*8/50,'s')
