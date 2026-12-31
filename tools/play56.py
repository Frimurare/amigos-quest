#lib - the food cellar: the last one is the ghost, it shows itself while he is on the floor; the bones count past 99
use('food'); level(27); s=st(); ok(s['left']==8 and kind()==23,'starts',s)
v.poke(C['ot']+2,[200]); q=set()
for k in range(12): shot('p%02d'%k); time.sleep(.22)
bones=lambda: v.peek(0x4800+25,3)
D=27
v.poke(0x4800+26,[D+9,D+8]); KEEP=True; v.poke(0x16,[250])
print('bones',list(bones()))
n=0
its=[]
t0=st()['left']
for i in range(v.peek(L['nitems'])[0]):
    if v.peek(L['taken']+i)[0]: continue
    b=list(bones()); v.poke(0x16,[250]); x,y=v.peek(L['i_x']+i)[0],v.peek(L['i_y']+i)[0]; place(max(0,2*(x-6)),max(0,y-10)); time.sleep(.3); print('item',i,b,'->',list(bones()),flush=True)
shot('g1'); ok(list(bones())[0]==D+1 and list(bones())[1]==D,'three digits',[c-D for c in bones()])
v.poke(0x2a,[1,1]); v.poke(0x1e,[1]); place(200,163); v.poke(0x10,[2]); v.pokes((C['os'],[0,0]),(C['ot'],[255,255]))
t=time.time(); ok(until(lambda:O1('os',2)==1,8),'the ghost comes though he is on the floor',round(time.time()-t,1),'s'); time.sleep(4); ok(O1('os',2)==1,'and stays'); shot('g2')
v.poke(0x16,[0]); time.sleep(1); ok(st()['h']==3,'does not bite down there')
v.poke(0x16,[250]); place(60,59); v.poke(0x10,[1]); v.joy(8); time.sleep(.1); v.joy(0); time.sleep(.5); print('up',st(),O1('ox',2),O1('oy',2)); e=time.time()+20
while time.time()<e and O1('os',2) not in (3,4):
    v.pokes((0x16,[250]),(C['os'],[0,0]),(C['ot'],[255,255])); v.poke(0x48,[0]); s=st()
    if abs(O1('ox',2)-s['x'])<34: v.joy(18); time.sleep(.12); v.joy(0)
    time.sleep(.3)
ok(O1('os',2) in (3,4),'the cloud is the end of it',st()); time.sleep(1); ok(st()['left']==0,'nothing left',st()); shot('g3')
