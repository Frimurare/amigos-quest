#lib - the server corner: everything in it
use('srv'); level(24); shot('a0'); s=st(); ok(s['left']==8 and kind()==20,'starts',s)
def quiet(): v.poke(C['os'],[0]*4); v.poke(C['ot'],[255]*4)
e=time.time()+8; r=[]
while time.time()<e: r.append([O1('ox',i)+256*O1('oxh',i) for i in range(4)]); v.poke(0x16,[250]); time.sleep(.1)
print('bugs',[(min(q[i] for q in r),max(q[i] for q in r)) for i in range(4)]); shot('a1')
# the wind: up to the fan, over to the machine; down holds him on the ground
quiet(); place(240,163); ys=[]; e=time.time()+4
while time.time()<e: ys.append(st()['y']); v.poke(0x16,[250])
ok(min(ys)<32,'the right fan lifts him',min(ys)); shot('b1'); v.joy(4); ok(until(lambda:st()['g'] and st()['y']==35,3),'on to the upper machine',st()); v.joy(0)
place(50,91); time.sleep(1.5); P('carry',0); P('pst',0,0,0); ok(st()['y']<50,'the left fan',st()); v.joy(2); time.sleep(2.5); ok(st()['y']==91 or st()['y']>91,'down against the wind',st()); v.joy(0)
# the switch
place(30,120); v.poke(0x10,[0]); ok(until(lambda:O1('pw')>0,2),'the switch',O1('pw'),st()); time.sleep(.3); shot('c1'); place(240,163); time.sleep(1); ok(st()['y']==163,'no wind',st())
ok(until(lambda:O1('pw')==0,14),'the power comes back'); time.sleep(.2); shot('c2')
# plugs: C cyan... each to its socket; a live socket bites
KEEP=False; P('carry',0); P('pst',0,0,0)
def crackles(k): return O1('sf',k) in (1,2) and ((v.peek(0x1d)[0]+[0,90,170][k])&255)<80
for k,(hx,hy,sx,sy) in enumerate([(26,22,20,5),(13,6,22,12),(14,13,23,17)]):
    quiet(); v.poke(0x17,[3]); v.poke(0x16,[250]); place(hx*8+8-12,hy*8+8-21); v.poke(0x10,[1]); ok(until(lambda:O1('carry')==k+1,1),'takes plug %d'%k,st()); time.sleep(.2); shot('d%d'%k)
    if k==1:
        until(lambda:crackles(k),8); place(sx*8+8-12,(sy+2)*8-21); v.poke(0x16,[0]); ok(until(lambda:st()['h']==2,2),'a shock',st()); time.sleep(.1); ok(O1('carry')==0 and O1('pst',k)==0,'and the plug is back'); shot('e'); place(hx*8+8-12,hy*8+8-21); until(lambda:O1('carry')==k+1,1)
    if k==2: P('pw',200)
    else: until(lambda:not crackles(k) and O1('sf',k)==0,8)
    n=st()['left']; v.poke(0x16,[250]); place(sx*8+8-12,(sy+2)*8-21); ok(until(lambda:O1('pst',k)==2,2),'in with it',n,st()['left']); time.sleep(.3); shot('f%d'%k); P('pw',1)
# bugs: bite, bark, kick, stomp, cloud
def bug(k,x,s=1,t=99,*more): v.pokes((C['os']+k,[s]),(C['ot']+k,[t]),(C['ox']+k,[x&255]),(C['oxh']+k,[x>>8]),(C['oy']+k,[[35,91,131,163][k]]),*more)
quiet(); v.poke(0x17,[3]); place(150,91); time.sleep(.2); v.poke(0x16,[0]); bug(1,154); ok(until(lambda:st()['h']==2,2),'bitten',st())
v.poke(0x16,[250]); quiet(); place(120,163); v.poke(0x11,[0]); time.sleep(.2); bug(3,160); fire(); print('bark',v.peek(0x13)[0],O('os',0,4),O('ox',0,4),st()); ok(until(lambda:O1('os',3)==2,1),'on its back',O('os',0,4)); time.sleep(.1); shot('g1'); a=sc(); v.joy(8); ok(until(lambda:O1('os',3)==3,2),'kicked',a,sc()); v.joy(0)
quiet(); bug(2,150,1,99,(0x0a,[150,0]),(0x0d,[100]),(0x10,[0]),(0x0e,[0,1])); ok(until(lambda:O1('os',2)==3,2),'stomped',sc()); quiet(); bug(1,150); cloud(150,91); ok(until(lambda:O1('os',1)==3,2),'bug spray',sc())
take(); onward(25,144)
print('end',st(),sc())
