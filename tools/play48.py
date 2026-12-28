#lib - the refrigerator: ice, eggs, the lamp, mould, the tin
use('frid'); level(26); shot('a0'); s=st(); ok(s['left']==8 and kind()==22,'starts',s)
def noegg(): v.pokes((C['os']+3,[0]),(C['ot']+3,[255]))
def lit(t=240): v.pokes((C['dark'],[0]),(C['lt'],[t]))
def still(): v.poke(C['svf'],[0,0])
# he slides
noegg(); place(60,163); time.sleep(.2); v.joy(8); time.sleep(1); v.joy(0); x=st()['x']; time.sleep(1.5); y=st()['x']; ok(y-x>12,'slides on',x,y); place(250,163); time.sleep(.1); v.joy(8); time.sleep(1.5); m=st()['x']; v.joy(0); ok(255<m<=280,'the wall',m)
# up the shelves
KEEP=True
def leap(name,x,y): safe(); still(); place(x,st()['y']); time.sleep(.1); still(); v.joy(1); time.sleep(.7); v.joy(0); time.sleep(.5); s=st(); ok(s['y']==y,name,s)
noegg(); lit(); leap('the drawers',200,123); leap('the middle',150,83); leap('the top',150,43); noegg(); shot('b1')
# dark: the lamp goes out, mould wakes up, his head against the lamp
P('lt',3); ok(until(lambda:O1('dark')==1,2),'dark'); time.sleep(.5); shot('c1'); a=[O1('ox',i) for i in range(3)]; time.sleep(1); b=[O1('ox',i) for i in range(3)]; ok(a!=b,'mould is about',a,b); still(); place(124,43); v.joy(1); ok(until(lambda:O1('dark')==0,2),'the lamp',st()); v.joy(0); time.sleep(.3); shot('c2'); a=[O1('ox',i) for i in range(3)]; time.sleep(1); ok(a==[O1('ox',i) for i in range(3)],'and it sleeps')
# mould bites in the dark only
KEEP=False; v.poke(0x17,[3]); lit(); time.sleep(1); still(); place(O1('ox',1)+256*O1('oxh',1),83); v.poke(0x16,[0]); time.sleep(.6); ok(st()['h']==3,'harmless in the light',st()); P('dark',1); P('lt',200); ok(until(lambda:st()['h']==2,2),'bites in the dark',st())
v.poke(0x16,[250]); lit(); time.sleep(.2); n=st()['left']; x=O1('ox',1)+256*O1('oxh',1); still(); place(x,60); v.poke(0x10,[0]); v.poke(0x0e,[0,1]); ok(until(lambda:O1('os',1)==3,2),'flat',n,st()['left'],sc()); shot('d1')
P('dark',1); P('lt',200); x=O1('ox',2); cloud(x,123); ok(until(lambda:O1('os',2)==3,2),'the cloud, in the dark too'); lit()
# an egg: rolls from shelf to shelf, hurts, breaks
v.poke(0x17,[3]); still(); place(270,43); v.poke(C['ot']+3,[1]); P('lt',240); path=[]; e=time.time()+22
while time.time()<e and len(path)<4000:
    if O1('os',3)==0 and path: break
    path.append((O1('ox',3)+256*O1('oxh',3),O1('oy',3))); v.poke(0x16,[250]); P('lt',240); still(); time.sleep(.02)
    if len(path)==12: shot('e1')
ys={p[1] for p in path}; ok({43,83,123,163}<=ys,'the egg goes all the way',path[::60]); shot('e2')
v.poke(0x17,[3]); still(); place(150,43); time.sleep(.2); v.poke(0x16,[0]); v.pokes((C['os']+3,[1]),(C['ox']+3,[110]),(C['oxh']+3,[0]),(C['oy']+3,[43]),(C['od']+3,[0])); ok(until(lambda:st()['h']==2,3),'hit by the egg',st())
v.poke(0x16,[250]); still(); v.pokes((C['os']+3,[1]),(C['ox']+3,[150]),(C['oxh']+3,[0]),(C['oy']+3,[43]),(C['od']+3,[0]),(0x0a,[160,0]),(0x0d,[20]),(0x10,[0]),(0x0e,[0,1])); a=sc(); ok(until(lambda:O1('os',4)>0,2),'cracks it',a,sc()); noegg()
# the tin
lit(); P('tn',60); time.sleep(.2); shot('f1'); P('tn',78); time.sleep(.2); shot('f2'); P('tn',84); still(); place(252,140); v.poke(0x10,[0]); ys=[]; e=time.time()+3
while time.time()<e: ys.append(st()['y']); v.poke(0x16,[250]); (shot('f3') if len(ys)==60 else None)
ok(min(ys)<50,'flies up',min(ys)); time.sleep(1.5); shot('f4')
newgame(lambda:(still(),noegg(),v.poke(0x16,[0]),v.pokes((C['dark'],[1]),(C['lt'],[250]),(C['os'],[1]*3)),place(O1('ox',1)+256*O1('oxh',1),83)),26,8)
level(26); noegg(); lit()
for i in range(3): noegg(); lit(); cloud(O1('ox',i)+256*O1('oxh',i),O1('oy',i)); until(lambda:O1('os',i)!=1,2); time.sleep(1)
take(); onward(27,10)
print('end',st(),sc())
