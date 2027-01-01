#lib - every level has its tune, the last ones and after a jump back; the crab takes seven farts
STROLL=(1,2,6,7,15,29); PAWS=(3,4,5,8,9,18,19,24,26); DASH=(11,23); DOOM=(10,)
def tune():
    a=v.peek(L['music']+1,2); a=a[0]+256*a[1]
    if a==0xc903 or (a==0xb012 and v.peek(0xb012,3)==bytes((0x4c,3,0xc9))): return 'dash'
    if a==0xb012 and kind() not in (8,13,15,20,22): return 'own'
    if v.peek(L['tr_hi'])[0]<0xc9: return 'stroll'
    return {12:'paws',9:'doom'}.get(v.peek(L['t_tempo'])[0],'?')
want=lambda n: 'stroll' if n in STROLL else 'paws' if n in PAWS else 'dash' if n in DASH else 'doom' if n in DOOM else 'own'
def moves():                     # the players write voice 1 all the time: the note counter goes on
    s=set()
    for _ in range(40): s.add(bytes(v.peek(0x34,16))); time.sleep(.02)
    return len(s)>3
def settled():                   # no loading picture, for a whole second
    e=time.time()+30; k=0
    while time.time()<e and k<10: k=k+1 if v.peek(L['p_n'])[0]==12 and v.peek(0xd011)[0]&0x7f==0x1b and v.peek(0xdd00)[0]&3==2 else 0; time.sleep(.1)
for n in [18,19,20,29,11,10,9,3,2,23,15,24,1]:
    if n!=1 or v.peek(0x4d)[0]!=1: level(n)
    settled()
    t=tune(); ok(t==want(n) and moves(),'level %d'%n,t,'want',want(n))
    if n==10: ok(v.peek(L['hp'])[0]==7,'seven farts',v.peek(L['hp'])[0])
