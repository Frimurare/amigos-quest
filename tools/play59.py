#lib - on a disk that is write protected: the game over screen: the churchyard, the skeleton dances, his place in the list, the list on the disk, H at the title
B=lambda: list(v.peek(0x0340,72)); O=" ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789=x!.'-"
def table(): b=B()[2:]; return [(''.join(O[c] for c in b[i*14:i*14+6]),''.join(O[c] for c in b[i*14+6:i*14+14]).strip()) for i in range(5)]
print(table()); ok(table()[0]==('010000','AMIGO') and table()[4]==('002000','A MOUSE'),'the list came from the disk')
def lose(score):
    v.poke(L['lives'],[1]); v.poke(0x17,[1]); v.poke(0x4800+14,[27+int(c) for c in score]); v.poke(0x16,[0]); e=time.time()+40
    while time.time()<e and v.peek(0x4800,4)!=bytes([7,1,13,5]): v.poke(0x16,[0]); place(v.peek(0x20)[0],163); time.sleep(.2)
    ok(v.peek(0x4800,4)==bytes([7,1,13,5]),'lost'); time.sleep(3); shot('a1')
    ok(until(lambda:v.peek(0x5c00+22*40)[0]==0x10 and v.peek(0xdd00)[0]&3==2 and v.peek(0xd011)[0]&0x30==0x30,60),'the churchyard')
lose('007000'); 
for k in range(14): v.screenshot('/tmp/amigo/s%02d.png'%k); time.sleep(.17)
time.sleep(1.5); ok(v.peek(0x24)[0]==0,'writes a name'); v.pokes((0x0277,[ord('U')]),(0xc6,[1])); time.sleep(.3); v.pokes((0x0277,[ord('F')]),(0xc6,[1])); time.sleep(.3); shot('c1'); fire(.2); time.sleep(1); shot('c2')
ok(until(lambda:v.peek(0x24)[0]==1 and any(v.peek(0x6000+24*320+80,120)),60),'saved'); time.sleep(1.5); shot('c3'); print(table()); ok(table()[2]==('007000','UF') and table()[1][1]=='MANVARG' and table()[4][1]=='THE CAT','third place, the others moved down')
fire(.2); ok(until(lambda:v.peek(L['intitle'])[0]==2,60),'the title'); time.sleep(1); shot('d1')
print('protected: the drive says',v.peek(0x90)[0])
