#lib - the food cellar: foam that lifts, corks, the ghost in the bottle
use('food'); level(27); shot('a0'); s=st(); ok(s['left']==8 and kind()==23,'starts',s)
def quiet(): v.pokes((C['os'],[0,0]),(C['ot'],[255,255]))
def nomice(): v.poke(0x2a,[1,1])
def still(): v.pokes((C['ls'],[0,0]),(C['lt'],[250,250]))
# mice: a bark, then caught
KEEP=False; safe(); quiet(); m=v.peek(0x20)[0]; place(m,163); time.sleep(.1); fire(); ok(until(lambda:st()['mg'][0]!=0,3),'mouse on the floor',st()); shot('b1')
# up: the lower shelf, on the bottle, the foam
KEEP=True; safe(); quiet(); place(110,163); v.poke(0x10,[2]); time.sleep(.2); jump(); s=st(); ok(s['y']==115,'the lower shelf',s)
quiet(); place(76,115); v.poke(0x10,[1]); time.sleep(.2); v.pokes((C['ls'],[0]),(C['lt'],[250])) if O1('ls')==0 else until(lambda:O1('ls')==0,12); quiet(); jump(); s=st(); ok(s['y']==83 and O1('rid')==1,'on the bottle',s,O1('rid')); shot('c1')
ok(until(lambda:O1('ls')==2,3),'pops'); time.sleep(.4); shot('c2'); ok(until(lambda:O1('ls')==3,4),'all the way up',st()); shot('c3'); s=st(); ok(s['y']==49,'lifted',s)
v.joy(8); time.sleep(.5); v.joy(0); time.sleep(.4); s=st(); ok(s['y']==59,'the upper shelf',s); ok(until(lambda:O1('ls')==0,8),'the foam sinks'); time.sleep(.2); shot('c4')
# drops through from the bottle too
quiet(); place(76,60); v.poke(0x10,[0]); ok(until(lambda:st()['y']==83,2),'lands on it',st()); time.sleep(.1); v.joy(2); time.sleep(.22); v.joy(0); time.sleep(.5); ok(st()['y']==115,'down from it',st())
# the other one, by itself
v.pokes((C['ls']+1,[0]),(C['lt']+1,[3])); ok(until(lambda:O1('ls',1)==3,6),'the other one'); shot('c5'); until(lambda:O1('ls',1)==0,8)
# the lying bottle
KEEP=False; quiet(); v.poke(0x17,[3]); place(150,115); v.poke(0x10,[1]); v.poke(C['ot'],[3]); ok(until(lambda:O1('os')==1,2),'trembles'); time.sleep(.3); shot('d1'); v.poke(0x16,[0]); ok(until(lambda:O1('os')==2,3),'shoots'); time.sleep(.2); shot('d2'); ok(until(lambda:st()['h']==2,3),'hit by the cork',st()); ok(until(lambda:O1('os')==0,4),'corked again')
# jumped over
v.poke(0x17,[3]); place(150,115); v.poke(0x10,[1]); v.pokes((C['ot'],[3]),(C['ot']+1,[255])); v.poke(0x16,[0]); until(lambda:O1('os')==2,4); until(lambda:O1('ox')+256*O1('oxh')<220,2); v.joy(1); until(lambda:O1('os')==0,3); v.joy(0); ok(st()['h']==3,'jumped over',st())
# the champagne
v.poke(0x16,[250]); quiet(); place(150,59); v.poke(0x10,[1]); v.poke(C['ot']+1,[3]); until(lambda:O1('os',1)==1,2); time.sleep(.3); shot('e1'); ok(until(lambda:O1('os',1)==2,3),'bang'); time.sleep(.3); shot('e2'); ys=[]; e=time.time()+8
while time.time()<e and O1('os',1)==2: ys.append(O1('oy',1)); time.sleep(.02)
ok(O1('os',1)==0 and min(ys)>3,'bounces and is gone',min(ys),max(ys))
quiet(); v.poke(0x17,[3]); place(150,59); v.poke(0x16,[0]); v.pokes((C['os']+1,[2]),(C['ot']+1,[4]),(C['ox']+1,[110]),(C['oxh']+1,[0]),(C['oy']+1,[50]),(C['od']+1,[0])); ok(until(lambda:st()['h']==2,3),'hit by it',st())
# the ghost
def g(): return O1('os',2)
v.poke(0x16,[250]); v.poke(0x17,[3]); quiet(); place(200,59); v.poke(0x10,[1]); v.poke(C['ot']+2,[3]) if g()==0 else None; v.joy(8); time.sleep(.1); v.joy(0); ok(until(lambda:g()==1,3),'comes'); x0=O1('ox',2); time.sleep(1); shot('f1'); x1=O1('ox',2); ok(x1>x0+15,'behind his back',x0,x1)
v.joy(4); time.sleep(.1); v.joy(0); time.sleep(.2); x0=O1('ox',2); time.sleep(.6); quiet(); x1=O1('ox',2); shot('f2'); ok(x1==x0,'shy',x0,x1); XS(2,150); v.pokes((C['oy']+2,[55])); fire(); ok(until(lambda:g()==2,2),'a bark sends it home'); ok(until(lambda:g()==0,5),'in its bottle')
quiet(); v.poke(C['ot']+2,[3]); v.joy(8); time.sleep(.1); v.joy(0); until(lambda:g()==1,3); XS(2,170); v.poke(C['oy']+2,[58]); v.poke(0x16,[0]); ok(until(lambda:st()['h']==2,4),'bites',st()); v.poke(0x16,[250]); n=st()['left']; XS(2,100); cloud(100,58); ok(until(lambda:g()>=3,2),'the cloud',n,st()['left'],sc()); shot('f3'); ok(until(lambda:g()==4,3),'gone')
newgame(lambda:(v.poke(0x16,[0]),v.pokes((C['os'],[2]),(C['ox'],[190]),(C['oxh'],[0]),(C['oy'],[113]),(C['od'],[2])),place(150,115),v.poke(0x10,[1])),27,8)
level(27); quiet(); nomice(); v.poke(0x1e,[6]); v.poke(C['ot']+2,[3]); place(200,59); v.poke(0x10,[1]); v.joy(8); time.sleep(.1); v.joy(0); until(lambda:g()==1,3); cloud(O1('ox',2),O1('oy',2)); until(lambda:g()==4,3); take(); onward(28,10)
print('end',st(),sc())
