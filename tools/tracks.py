"""Old tunes for src/tracks.asm, written from memory of the scores, all of them out of copyright: Edvard Grieg, Morgenstemning (op. 46 no 1, 1875) for the birch and
I Dovregubbens hall (op. 46 no 4, 1875) for the Rat King; C M Bellman, Gubben Noak (Fredmans saanger 35, 1791) for the food cellar. -> build/tune_*.inc"""
from music import midi
def notes(s,t=0):                                    # 'E4:2 r:1' -> note, steps
    o=[]
    for z in s.split():
        if z=='|': continue
        n,d=z.split(':'); m=255 if n=='r' else midi(n)+t-24; assert m==255 or 0<=m<56,(z,m); o+=[m,int(d)]
    return o
def write(name,voices,ad=None,sr=0,wave=0,pw=0,lab='tr'):    # without instruments: another tune for the same player, its labels sg0-2
    n=[sum(v[1::2]) for v in voices]; assert all(n[0]%k==0 for k in n),(name,n)       # a shorter voice goes round several times
    f=lambda b: ','.join(map(str,b)); o='; made by tools/tracks.py\n'
    for i,v in enumerate(voices):
        v=v+[254]
        for k in range(0,len(v),20): o+=(f'{lab}{i}' if k==0 else '').ljust(8)+'!byte '+f(v[k:k+20])+'\n'
    if ad is not None: o+='tr_lo   !byte <tr0,<tr1,<tr2\ntr_hi   !byte >tr0,>tr1,>tr2\n'
    for l,b in (('t_ad',ad),('t_sr',sr),('t_wave',wave),('t_pw',pw)) if ad is not None else (): o+=l.ljust(8)+'!byte '+f(b)+'\n'
    open(f'../build/tune_{name}.inc','w').write(o); print('tune',name,n[0],'steps',sum(map(len,voices)),'bytes')
if __name__=='__main__':
    # Morgenstemning, 6/8, a step = a sixteenth
    M='B4:2 G#4:2 F#4:2 E4:2 F#4:2 G#4:2 | B4:2 G#4:2 F#4:2 E4:2 F#4:1 G#4:1 F#4:1 G#4:1 | B4:2 G#4:2 B4:2 C#5:2 G#4:2 C#5:2 | B4:2 G#4:2 F#4:2 E4:6'
    A='E3:12 | E3:12 | E3:6 C#3:6 | E3:12'; H='B3:6 G#3:6 | B3:6 G#3:6 | G#3:6 E3:6 | B3:6 G#3:6'
    k=(-4,0,-4,1)
    write('dawn',[sum((notes(M,t) for t in k),[]),sum((notes(H,t) for t in k),[]),sum((notes(A,t-12) for t in k),[])],(0x36,0x67,0x29),(0xa8,0x68,0x89),(0x11,0x11,0x11),(8,8,8))
    # Dovregubben, 4/4, a step = an eighth
    a='B2:1 C#3:1 D3:1 E3:1 F#3:1 D3:1 F#3:2 | F3:1 C#3:1 F3:2 E3:1 C3:1 E3:2 | B2:1 C#3:1 D3:1 E3:1 F#3:1 D3:1 F#3:1 B3:1 | A3:1 F#3:1 D3:1 F#3:1 A3:4'
    b='F#3:1 G#3:1 A#3:1 B3:1 C#4:1 A#3:1 C#4:2 | D4:1 A#3:1 D4:2 C#4:1 A#3:1 C#4:2 | F#3:1 G#3:1 A#3:1 B3:1 C#4:1 A#3:1 C#4:2 | D4:1 A#3:1 D4:2 C#4:4'
    u=lambda r,q: ' '.join(f'{r}:1 r:1 {q}:1 r:1' for _ in (0,1))                  # um pa um pa
    ba=[u('B1','F#2'),u('B1','F2'),u('B1','F#2'),u('D2','A2')]; bb=[u('F#2','C#3'),u('F#2','D3'),u('F#2','C#3'),'F#2:1 r:1 D3:1 r:1 F#2:1 r:3']
    pa=[' '.join('r:1 %s:1'%n for n in s.split()) for s in ('D3 D3 D3 D3','C#3 C#3 C3 C3','D3 D3 D3 D3','F#3 F#3 F#3 F#3','A#3 A#3 A#3 A#3','B3 B3 A#3 A#3','A#3 A#3 A#3 A#3','B3 B3 A#3 A#3')]
    j=lambda l: notes(' '.join(l))
    write('king',[notes(a)+notes(b)+notes(a,12)+notes(b,12),j(pa),j(ba)+j(bb)],(0x05,0x04,0x05),(0x68,0x44,0x88),(0x41,0x41,0x21),(8,3,8))
    # Gubben Noak, 2/4, a step = an eighth
    g='G4:2 G4:2 | G4:2 B4:2 | A4:2 A4:2 | A4:2 C5:2 | B4:2 B4:2 | A4:2 A4:2 | G4:6 r:2'
    m='B4:2 B4:2 | B4:2 B4:2 | D5:4 | C5:4 | A4:2 A4:1 A4:1 | A4:2 A4:2 | C5:4 | B4:4'
    c1='G2:2 D3:2 G2:2 D3:2 | D2:2 D3:2 D2:2 D3:2 | G2:2 D3:2 D2:2 D3:2 | G2:2 D3:2 G2:4'; c2='G2:2 D3:2 G2:2 D3:2 | G2:2 D3:2 D2:2 D3:2 | D2:2 D3:2 D2:2 D3:2 | D2:2 D3:2 G2:4'
    h1='r:2 B3:2 r:2 B3:2 | r:2 C4:2 r:2 C4:2 | r:2 B3:2 r:2 F#3:2 | r:2 B3:2 r:4'; h2='r:2 B3:2 r:2 B3:2 | r:2 B3:2 r:2 F#3:2 | r:2 C4:2 r:2 C4:2 | r:2 C4:2 r:4'
    write('noak',[notes(g+' '+m+' '+g),notes(h1+' '+h2+' '+h1),notes(c1+' '+c2+' '+c1)],(0x08,0x04,0x06),(0x48,0x33,0x88),(0x41,0x11,0x11),(4,8,8))
    # the old folk tune of Du gamla, Du fria (Dybeck 1844), 4/4, a step = a sixteenth; when the Rat King has lost
    a='D4:2 | G4:3 F#4:1 G4:2 A4:2 B4:2 G4:2 C5:2 B4:2 | A4:8 G4:4 r:2'
    b='B4:2 | B4:4 G4:2 G4:2 G4:4 A4:2 B4:2 | B4:4 A4:2 G4:2 F#4:4 r:2 A4:2 | A4:4 F#4:2 G4:2 A4:2 F#4:2 B4:3 G4:1 | A4:8 D4:4 r:2'
    d='D4:2 | G4:4 G4:2 A4:2 F#4:4 F#4:2 G4:2 | E4:3 D4:1 E4:2 F#4:2 D4:4 r:2'
    ch='G G G C D D G G G G E D G D D D D D D G D D D D G G D D A A D D G G G C D D G G'.split()
    ba={'G':'G2','C':'C3','D':'D2','A':'A2','E':'E2'}; ha={'G':'B3','C':'E4','D':'A3','A':'C#4','E':'B3'}
    q=lambda m: 'r:2 | '+' '.join(m[c]+':4' for c in ch[:-1])+' '+m[ch[-1]]+':2'
    write('song',[notes(' | '.join((a,b,d,a))),notes(q(ha)),notes(q(ba))],lab='sg')
