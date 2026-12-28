#lib - the Rat King: cheese, the quake, dizzy, three crowns, a small rat
use('king'); level(28); shot('a0'); s=st(); ok(s['left']==5 and kind()==24,'starts',s)
ks=lambda: O1('ks')
kx=lambda: O1('ox')+256*O1('oxh')
def state(n,t): v.pokes((C['ks'],[n]),(C['kt'],[t]))
def norats(): v.pokes((C['os']+2,[0,0]),(C['ot']+2,[255,255]))
# he comes after him, and bites
KEEP=True; safe(); norats(); place(260,163); v.poke(0x10,[2]); state(1,200); x0=kx(); time.sleep(2); state(1,200); x1=kx(); ok(x1>x0+20,'walks after him',x0,x1); shot('b1')
KEEP=False; v.poke(0x17,[3]); state(1,200); place(kx()+12,163); v.poke(0x10,[2]); v.poke(0x16,[0]); ok(until(lambda:st()['h']==2,2),'bites',st())
# cheese: where he stands, on each height
for y,name in ((163,'floor'),(115,'shelf'),(67,'balcony')):
    KEEP=False; v.poke(0x17,[3]); norats(); v.pokes((C['ox'],[200]),(C['oxh'],[0]),(C['os']+1,[0])); place(60 if y>70 else 90,y); v.poke(0x10,[1]); state(2,44); v.poke(0x16,[0]); time.sleep(.55); shot('c'+name[0]); r=until(lambda:st()['h']==2 or O1('os',1)==2,4); print('x',O1('ox',1),O1('oy',1)); ok(r and abs((O1('ox',1)+256*O1('oxh',1))-st()['x'])<34,'cheese on the '+name,st()['h'],O1('ox',1),O1('oy',1),st()['x']); state(1,200)
# cheese on the floor is food
v.poke(0x16,[250]); a=sc(); v.pokes((C['os']+1,[2]),(C['ot']+1,[100]),(C['ox']+1,[60]),(C['oxh']+1,[0]),(C['oy']+1,[163])); place(60,163); ok(until(lambda:O1('os',1)==0,1) and sc()!=a,'eats it',a,sc())
# the quake: hurts on the floor, not in the air, not on a shelf
def quake(y,j=0):
    v.poke(0x17,[3]); norats(); v.pokes((C['ox'],[240]),(C['oxh'],[0]),(C['os']+1,[0])); place(60,y); v.poke(0x10,[1]); state(3,20); v.poke(0x16,[0]); until(lambda:ks()==4,2)
    if j: until(lambda:O1('ovl')<128 and O1('oy')>118,2); v.joy(1)
    until(lambda:O1('shake')>0,2); time.sleep(.1); shot('d%d'%y) if not j else None; v.joy(0); return st()['h']
ok(quake(163)==2,'the floor shakes'); ok(quake(115)==3,'safe on the shelf'); ok(quake(163,1)==3,'safe in the air')
# a bark
v.poke(0x16,[250]); P('deaf',0); state(1,200); place(kx()-50,163) ; time.sleep(.1); fire(); ok(until(lambda:ks()==5,1),'a bark holds him'); time.sleep(.2); shot('e1'); ok(until(lambda:ks()==1,3),'for a while')
# the cloud, three times
KEEP=True
for i in range(3):
    v.poke(C['ot']+2,[3,120]) if i==1 else norats(); safe(); state(1,200); v.pokes((C['ox'],[150]),(C['oxh'],[0])); cloud(160,163); ok(until(lambda:ks()==6,2),'dizzy',i); time.sleep(.4); shot('f%d'%i); place(kx()+12,110); v.poke(0x10,[0]); v.poke(0x0e,[0,1]); ok(until(lambda:O1('crowns')==i+1,2),'his crown',O1('crowns'),sc(),O1('t_tempo')); time.sleep(.2); shot('g%d'%i)
    if i<2: ok(until(lambda:ks() in (3,4),4),'has another, and jumps'); shot('k%d'%i); until(lambda:ks()==1,3); shot('h%d'%i)
ok(until(lambda:ks()==9,6),'a small rat runs away',st()['left']); shot('i1'); v.joy(8); time.sleep(.4); v.joy(0); shot('i2')
newgame(lambda:(state(1,250),v.pokes((C['ox'],[150]),(C['oxh'],[0])),place(160,163),v.poke(0x16,[0])),28,5)
level(28); norats(); KEEP=True; P('crowns',2); state(6,200); place(kx()+12,110); v.poke(0x10,[0]); v.poke(0x0e,[0,1]); print('last',until(lambda:O1('crowns')==3,2),st(),ks()); time.sleep(1); take(4); onward(29,10)
print('end',st(),sc())
