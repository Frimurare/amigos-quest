#lib - the giant birch: up the trunk, the top
use('birch'); level(25); s=st(); shot('a0'); ok(kind()==21 and s['y']==163,'starts',s)
hs=lambda: O1('hs')
def clear(): v.poke(C['os'],[0]*5); (P('gust',0),P('wt',250),v.poke(C['ot'],[250]*2)) if O1('attop') and v.peek(0xd011)[0]&0x10 else None
def up(n,t=20):                  # climbs to height n with nothing in the way
    e=time.time()+t; v.joy(1)
    while hs()<n and time.time()<e: clear(); v.poke(0x16,[250]); time.sleep(.01)
    v.joy(0)
v.joy(1); time.sleep(.5); y0=st()['y']; shot('a1'); until(lambda:hs()>=2,6); shot('a2'); until(lambda:hs()>=4,6); v.joy(0); shot('a3'); s=st(); ok(s['y']==112 and hs()>=4,'climbs',y0,s,hs())
v.joy(8); time.sleep(2); x1=st()['x']; v.joy(4); time.sleep(3); x0=st()['x']; v.joy(0); ok(x0==92 and x1==204,'stays on the trunk',x0,x1)
v.joy(2); time.sleep(.5); v.joy(0); ok(st()['y']>120,'down',st()['y'])
def obj(k,kind_,x,y,ot=0,od=0,*more): v.pokes((C['os']+k,[kind_]),(C['ox']+k,[x&255]),(C['oxh']+k,[x>>8]),(C['oy']+k,[y]),(C['ot']+k,[ot]),(C['od']+k,[od]),(C['ob']+k,[y if O1('attop') else x&255]),(C['ovl']+k,[1]),(C['ovf']+k,[0]),*more)
W,T,M,SW,ST,BO,LE,DE=range(1,9)
# a twig: shakes, falls, hurts
KEEP=False; clear(); v.poke(0x17,[3]); place(150,112); v.poke(0x16,[0]); obj(0,W,150,22,40); time.sleep(.3); shot('b1'); ok(until(lambda:O1('os')==T,2),'falls'); time.sleep(.3); shot('b2'); ok(until(lambda:st()['h']==2,3),'hit',st())
# he who waits gets one
clear(); v.poke(0x16,[250]); P('lazy',2); ok(until(lambda:O1('os',4)==W,1),'lazy',O('os',0,5))
# a stub stops him, beside it he gets on
clear(); obj(1,ST,150,98); place(150,112); P('cy',112); h=hs(); v.joy(1); time.sleep(.7); a=hs(); ok(a==h,'the stub is in the way',h,a); shot('c1'); v.joy(9); time.sleep(.6); v.joy(1); time.sleep(.6); v.joy(0); ok(hs()>a or O1('os',1)==0,'round it',hs())
# a hanging twig: slips
clear(); v.poke(0x17,[3]); v.poke(0x16,[0]); place(150,112); P('cy',112); obj(2,SW,150,108); ok(until(lambda:O1('slip')>0,2),'slips'); time.sleep(.3); shot('d1'); time.sleep(.6); ok(st()['y']>140 and st()['h']==3,'further down',st())
# a magpie: bites, a bark turns it
clear(); v.poke(0x16,[0]); obj(1,M,60,O1('cy'),0,0); ok(until(lambda:st()['h']==2,3),'the magpie bites',st()); clear(); v.poke(0x16,[250]); obj(1,M,60,O1('cy'),0,0); time.sleep(.1); shot('e1'); fire(); ok(until(lambda:O1('od',1)==2,1),'a bark turns it',sc())
# a bone, wind
clear(); b=v.peek(0x4800+27)[0]; obj(3,BO,st()['x'],O1('cy')); ok(until(lambda:v.peek(0x4800+27)[0]==b+1,1),'a bone'); clear(); place(150,112); v.pokes((C['gust'],[149]),(C['wd'],[0])); until(lambda:O1('gust')<80,3); shot('f1'); until(lambda:O1('gust')==0,3); ok(st()['x']>180,'the wind',st()['x'],O('os',0,5))
# the script, by itself
KEEP=True; seen=set(); e=time.time()+60; v.joy(1)
while hs()<90 and time.time()<e: seen|=set(O('os',0,5)); v.poke(0x16,[250]); k=[i for i in range(5) if O1('os',i)==ST]; [v.poke(C['os']+i,[0]) for i in k]; time.sleep(.05)
v.joy(0); shot('g1'); ok({1,2,3,4,5,6}<=seen,'everything has come',seen,hs())
KEEP=False; clear(); up(102,20); clear(); lv=v.peek(L['lives'])[0]; v.poke(0x17,[1]); v.poke(0x16,[0]); obj(0,T,st()['x'],80); ok(until(lambda:v.peek(L['lives'])[0]==lv-1,6),'a life less'); time.sleep(1); ok(until(lambda:st()['h']==3 and v.peek(0xd011)[0]&0x10 and st()['y']>150,30),'begins halfway',hs(),O1('sp_')); time.sleep(1); shot('g2'); KEEP=True
up(199,60); shot('h0'); up(200,5); ok(until(lambda:O1('attop')==1 and v.peek(0xd011)[0]&0x10 and st()['y']>150,5),'at the top',st()); time.sleep(.5); shot('h1'); ok(st()['left']==5,'five things',st())
KEEP=True
for name,x,y in (('branch 1',80,123),('trunk side',100,83),('left top',60,43)): clear(); J(name,x,y)
place(150,155); time.sleep(.3); clear(); go(170); J('right low',190,115); J('right high',200,67); go(180); jump(150); time.sleep(.3); s=st(); ok(s['y']==35,'the nest',s); shot('i1')
# magpies up there: bite, stomp, cloud
KEEP=False; v.poke(0x17,[3]); clear(); place(100,155); v.poke(0x10,[2]); time.sleep(.2); v.poke(0x16,[0]); obj(0,M,40,155); ok(until(lambda:st()['h']==2,4),'bitten',st()); shot('j1')
v.poke(0x16,[250]); clear(); time.sleep(.1); obj(1,M,136,150,0,0,(0x0a,[150,0]),(0x0d,[120]),(0x10,[0]),(0x0e,[0,1]),(C['ob']+1,[150])); ok(until(lambda:O1('os',1)==DE,2),'stomped',sc()); obj(1,M,100,120); cloud(100,120); ok(until(lambda:O1('os',1)==DE,2),'the cloud')
# a lost life begins at the top
lv=v.peek(L['lives'])[0]; v.poke(0x17,[1]); clear(); v.poke(0x16,[0]); obj(0,M,st()['x']-30,st()['y']); ok(until(lambda:v.peek(L['lives'])[0]==lv-1,6),'a life less'); time.sleep(1); ok(until(lambda:st()['h']==3 and v.peek(0xd011)[0]&0x10 and st()['left']==5,30),'at the top again',st(),O1('attop')); time.sleep(1); shot('k1')
take(); onward(26,60)
print('end',st(),sc())
