"""The office upstairs, group 9: level 19. After Ulf's photos (ref/office-desk.jpg, ref/office-sofa.jpg), no christmas. The way out is the shrimp tank on the desk.
See src/office.asm and tools/offspr.py."""
import random
from c64pic import Pic
from level import *
from yard import nomice,put,fit
from bed import snap
B2='../build/'
FLOW=[".P..","PKP.",".PK.","..KP","..K.",".K..","....","...."]
KEYU=["KKKK","KWWW","KWWW","KWWW","KWWW","K...","KKKK","KKKK"]
KEYD=["....","....","KKKK","K...","KWWW","KWWW","KKKK","KKKK"]
CAB=["....","....","....","KK..","..KK","....","KKKK","...."]
SP1=["Y..Y",".Y.Y","YWY.",".WWY","YWWY",".YWY","KYKK","Y..Y"]
SP2=["..Y.","Y.Y.",".YWY","YWW.","YWWY","YWY.","KKYK",".Y.."]
LIDS=["KKKKKKKK","KKWWWWKK","KKKKKKKK","KKKKKKKK","KKKKKKKK","KKKKKKKK","WWWWWWWW","KKKKKKKK","KKKGKKKK","KGKKGKKK","KKGGKKKG","KKGKKKGK","KGGKKKGG","KKKGKGKK","GKKGGKKK","KGKGKKGK"]
LIDO=["W......W","........","..W..W..","W......W","........",".W.WW.W.","WWWWWWWW","KWKWWKWK","KWKGWKKK","KGKWGKWK","KKGGKKKG","KKGKKKGK","KGGKKKGG","KKKGKGKK","GKKGGKKK","KGKGKKGK"]
def office():
    BANDS=[(0,K,DG,O),(2,LG,K,W),(23,BR,K,O)]
    p=Pic(BANDS,hires_rows=(0,1)); L=Level(p,19,'office'); r=p.rect; L.kind=15; q=random.Random(3)
    COD={'.':0,'K':1,'W':2}; enc=lambda t: bytes(sum(COD.get(ch,3)<<(6-2*i) for i,ch in enumerate(z)) for z in t)
    four=lambda t: [enc([z[c*4:c*4+4] for z in t[w*8:w*8+8]]) for w in (0,1) for c in (0,1)]
    L.ring=[enc(CAB)]+[bytes([0]*7+[i+1]) for i in range(4)]+four(LIDS)+four(LIDO)          # the lid of the tank: shut and open, see swapexit
    # the ceiling, the slope and its white rail, the wallpaper
    r(0,16,320,4,W); r(0,20,320,1,K)
    r(88,32,232,4,W); r(88,36,232,1,K)
    for i in range(12): r(88-i*2,32-i,4,4,W); r(88-i*2,36-i,2,1,K)
    for c,row in ((13,3),(19,3),(25,3),(31,3),(37,3),(22,6),(27,9),(22,9),(34,10),(38,8),(29,5),(39,14),(12,18),(15,17),(19,18),(13,21),(33,18),(38,17),(34,20)): p.art(c*8,row*8,FLOW,{'P':P,'K':K})
    # the window by night, purple curtains on their rail
    r(20,48,48,64,K); r(22,49,44,62,W); r(24,51,18,58,K); r(46,51,18,58,K)
    for y in range(52,108,4): r(46,y,18,1,W)          # the blind on one side
    for x,y in ((28,58),(36,70),(30,88)): r(x,y,2,1,W)
    for x0,w in ((4,20),(64,20)):
        r(x0,44,w,68,P)
        for x in range(x0+2,x0+w,6): r(x,44,2,68,K)
    r(0,40,92,3,W); r(0,43,92,1,K); L.stand(5,0,11)
    r(8,112,76,4,W); r(8,116,76,1,K); L.stand(14,1,10)
    # radiator
    r(16,124,60,42,K); r(18,125,56,40,W)
    for x in range(22,74,4): r(x,127,2,35,LG)
    r(18,162,56,1,K)
    # Amigo's own bed
    r(8,172,56,12,K); r(10,172,52,11,R); r(16,170,40,8,W); r(16,169,40,1,K); r(8,171,8,1,K); r(56,171,8,1,K); r(16,178,40,1,K)
    # the desk
    r(88,128,232,5,W); r(88,127,232,1,K) if False else None; r(88,128,232,1,K); r(88,133,232,1,K); L.stand(16,11,40)
    for x in (92,308): r(x,134,8,50,K); r(x+2,134,4,49,W)
    # the monitor
    r(88,56,80,48,K); r(94,63,68,34,LG); r(120,104,16,12,K); r(104,116,48,4,K); L.stand(7,11,21)
    r(120,51,12,5,K) if False else None
    # the keyboard, one key to a cell
    for c in range(12,20): r(c*8,120,8,8,LG); p.art(c*8,120,KEYU,{'K':K,'W':W})
    L.stand(15,12,20)
    # the shrimp tank
    r(168,96,40,32,K); r(172,102,32,1,W)
    for x,y,h in ((172,108,12),(174,104,7),(194,106,14),(198,110,10),(202,105,8),(184,113,8),(190,114,6)):
        for i in range(h): r(x+(i//2%2)*2,y+i,2,1,G)
    p.art(178,114,["RR..",".RRR"],{'R':R}); r(172,120,32,2,G); r(172,122,32,1,K)
    p.art(176,96,LIDS,{'K':K,'W':W,'G':G}); L.stand(12,21,26); L.exit=(92,88)
    # the printer
    r(208,104,40,24,K); r(210,105,36,5,W); r(210,113,26,9,W); r(212,114,22,7,K); r(238,113,8,12,W); r(240,115,4,8,LG); r(212,123,24,2,W); L.stand(13,26,31)
    # the lamp: a long bar
    r(256,68,4,56,K); r(248,124,20,4,K); r(232,64,72,4,K); r(234,68,68,1,Y); L.stand(8,29,38)
    # the coffee maker
    r(280,96,32,32,K); r(282,97,28,5,W); r(284,99,4,1,R); r(288,106,16,16,W); r(290,112,12,9,R); r(304,108,4,10,W); L.stand(12,35,39)
    # drawers and the computer
    r(168,134,48,50,K); r(170,134,44,49,W)
    for y in (147,160): r(170,y,44,1,K)
    for y in (139,152,165): r(186,y,14,2,K)
    r(224,136,32,40,K); r(226,137,28,38,W); r(230,137,2,38,K); r(236,142,14,1,K); r(236,145,14,1,K); r(238,150,2,1,G)
    # the waste basket
    r(128,160,24,24,K); r(130,162,20,20,C); r(130,166,20,1,K)
    for x in (134,140,146): r(x,168,1 if False else 2,14,K)
    # the cable on the floor, with a socket at each end
    r(0,184,320,1,K)
    for c in range(27,39): r(c*8,176,8,8,LG); p.art(c*8,176,CAB,{'K':K})
    r(312,168,8,16,K); r(314,170,6,12,W); r(316,173,2,2,K); r(316,177,2,2,K)
    for y,o in ((191,0),(198,40)):
        r(0,y,320,1,K)
        for x in range(o,320,80): r(x,y-6,2,6,K)
    L.stand(23,0,40,2)
    fit(p,(R,Y,P,B,G,C))
    put(L,'bone',3,3,LG); put(L,'bone',14,5,LG); put(L,'bone',33,6,LG); put(L,'bone',35,19,LG); put(L,'sausage',17,18,LG)
    T={}; z=Pic([(0,LG,K,W)])
    for n,a in (('kyu',KEYU),('kyd',KEYD),('cab',CAB),('sp1',SP1),('sp2',SP2)): z.rect(0,0,8,8,LG); z.art(0,0,a,{'K':K,'W':W,'Y':Y}); T[n]=snap(z,0,0,1,1)
    L.tiles=T; nomice(L); L.mux=182; L.write(BANDS[1][1:],BANDS[2][1:],(22,23))
    o='; made by tools/office.py\n'+''.join(f'{n}_c = {a[0]}\n' for n,(a,_) in L.tnum.items())
    A=' ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    for n,t in (('t_mail',('DEAR ULF','SEND ME ','SAUSAGES','WOOF')),('t_sent',('        ','  MAIL  ','  SENT  ','        ')),('t_swim',('WELL    ','DONE    ','NOW TAKE','A SWIM  '))):
        s=''.join(x.ljust(8) for x in t); o+=n.ljust(8)+'!byte '+','.join(str(A.index(c)) for c in s)+'\n'
    open(B2+'off_tiles.inc','w').write(o)
if __name__=='__main__': office()
