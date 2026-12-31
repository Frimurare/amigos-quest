#lib - started from the disk that play57 has saved on (SNAP=build/snap2): his name is still there. Then the ending: a better score, saved as well
B=lambda: list(v.peek(0x0340,72)); O=" ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789=x!.'-"
def table(): b=B()[2:]; return [(''.join(O[c] for c in b[i*14:i*14+6]),''.join(O[c] for c in b[i*14+6:i*14+14]).strip()) for i in range(5)]
print(table()); ok(table()[2]==('007000','UF'),'still there')
level(29); v.poke(L['bfound'],[7,0,12,0]); v.poke(0x4800+14,[27,28,28,27,27,27]); v.poke(0x4d,[29]); v.poke(0x1c,[1]); time.sleep(.4); fire(.2)
ok(until(lambda:v.peek(0x5c00+22*40)[0]==0x10 and v.peek(0xd011)[0]&0x30==0x30 and v.peek(0xdd00)[0]&3==2,60),'the ending'); time.sleep(2)
for c in 'AMIGO': v.pokes((0x0277,[ord(c)]),(0xc6,[1])); time.sleep(.3)
shot('a1'); fire(.2); ok(until(lambda:v.peek(0x34)[0]==1 and any(v.peek(0x6000+24*320+80,120)),60),'saved'); time.sleep(1.5); shot('a2'); print(table()); ok(table()[0]==('011000','AMIGO') and table()[1]==('010000','AMIGO') and table()[3][1]=='UF','first place')
fire(.2); ok(until(lambda:v.peek(L['intitle'])[0]==2,60),'the title'); time.sleep(1); shot('a3')
