#lib - the ending counts the bonus levels he has found, a new game starts from none
bf=lambda: list(v.peek(L['bfound'],4))
def end(found,name,shots):
    level(29); v.poke(L['bfound'],found); v.poke(0x4800+14,[27,27,28,27,27,27]); v.poke(0x4d,[29]); v.poke(0x1c,[1]); time.sleep(.4); fire(.2); t=time.time()
    while (v.peek(0xd011)[0]&0x20==0 or v.peek(0x5c00+22*40)[0]!=0x10) and time.time()-t<40: time.sleep(.1)
    time.sleep(3); shot(shots); a=v.peek(0x6000+23*320,320); v.poke(L['bfound'],[9]*4); fire(.2); ok(until(lambda:v.peek(L['intitle'])[0]==2,60),'the title'); time.sleep(1); fire(.2); ok(until(lambda:v.peek(0x4d)[0]==1 and st()['h']==3 and st()['left']==5 and v.peek(0xd011)[0]&0x7f==0x1b,60),name); time.sleep(2); ok(bf()==[0]*4,'and none in the new game',bf()); ok(v.peek(L['lives'])[0]==5,'five lives'); return a
ok(bf()==[0]*4,'none at the start',bf()); r=[end(f,n,s) for f,n,s in (([0]*4,'none','a0'),([7,0,12,0],'two','a1'),([7,10,12,14],'all of them','a2'))]
ok(len(set(r))==3,'three different texts')
