"""Level 2: down in the kitchen sink, cut open. Over the dishes to the tap, the water rises and drowns the big rat, then pull the plug.
$d021 below the split line = water, so nothing outside the basin may use it there."""
import random
from c64pic import Pic
from level import *
BANDS=[(0,K,DG,O),(2,LG,K,O),(23,14,K,O)]
p=Pic(BANDS,hires_rows=(0,1)); L=Level(p,2,'sink'); r=p.rect; q=random.Random(4)
L.kind=1
# ---- tiled wall
for y in (32,48): r(0,y-1,320,1,W)
for row,o in ((2,0),(3,0),(4,16),(5,16),(6,0),(7,0)):
    for x in range(o,320,32): r(x,row*8,2,8,W)
# small shelf with a meatball
r(8,32,40,16,LG)
r(8,40,32,1,K); r(8,41,32,2,Y); r(8,43,32,2,O); r(8,45,32,1,K); r(8,40,2,6,K); r(38,40,2,6,K); r(14,46,4,2,K); r(30,46,4,2,K)
L.stand(5,1,5)
# hanging things: ladle, whisk and a towel
r(80,20,96,1,K); r(80,21,96,1,W); r(80,22,96,1,K)
r(92,23,2,18,K); r(88,41,10,1,K); r(86,42,14,3,K); r(88,45,10,2,K)
r(112,23,2,14,K)
for a,w in ((108,2),(112,2),(116,2)): r(a,37,2,12,K)
r(108,49,10,1,K); r(108,37,10,1,K)
r(142,23,2,1,K); r(160,23,2,1,K); r(136,24,32,32,K); r(138,25,28,30,R)
for y in (30,32,46,48): r(138,y,28,1,K)
for x in range(138,166,4): r(x,53,2,2,K)
# ---- far edge of the basin
r(48,64,224,1,K); r(48,65,224,1,W); r(48,67,224,1,K)
# ---- worktop on both sides, cupboards below
def door(x,y,w,h,knob):
    r(x,y,w,h,O); r(x,y,w,1,Y); r(x,y,2,h,Y); r(x+w-2,y,2,h,K); r(x,y+h-1,w,1,K)
    r(x+6,y+5,w-14,1,K); r(x+6,y+5,2,h-11,K); r(x+6,y+h-7,w-14,1,Y); r(x+w-10,y+5,2,h-12,Y)
    r(x+(w-6 if knob>0 else 2),y+20,2,8,K)
for a,b,k in ((0,48,-1),(272,48,1)):
    r(a,64,b,1,K); r(a,65,b,2,Y); r(a,67,b,3,O); r(a,70,b,2,K)
for x,k in ((0,1),(288,-1)): r(x,72,32,112,K); door(x,72,32,112,k)
for x in (32,280):
    r(x,72,8,112,O); r(x,72,8,1,K)
r(36,72,2,112,W); r(38,72,2,112,K); r(280,72,2,112,K); r(282,72,2,112,W); r(34,72,2,112,K); r(284,72,2,112,K)
# ---- the steel: a few reflections, they show in the water as well
for x,y,h in ((48,80,40),(52,76,16),(268,84,34),(56,136,24),(184,76,12)): r(x,y,2,h,W)
for row in range(9,22):
    for c in range(7,33):
        if q.random()<.10: r(c*8+q.randrange(3)*2,row*8+q.randrange(7),q.choice((2,4)),1,W)
# ---- floor of the basin, drain and pipe
r(0,184,320,16,O); r(0,184,320,1,K); r(36,185,248,3,W); r(36,188,248,1,K)
r(0,189,320,11,K)
for x in range(0,320,32): r(x+2,192,28,8,O); r(x+2,192,28,1,Y)
code={'D':1,'L':2,'W':3}
SHUT=["DDDDDDDDDDDDDDDD","WWWWWWWWWWWWWWWW","WDDWDDWDDWDDWDDW","WDDWDDWDDWDDWDDW","WDDWDDWDDWDDWDDW","WWWWWWWWWWWWWWWW","DDDDDDDDDDDDDDDD","DDDDDDDDDDDDDDDD"]
OPEN=["DDDDDDDDDDDDDDDD","WDDDDDDDDDDDDDDW","WDWWDDDWWDDDWWDW","WDDWWDWWWWDWWDDW","DWDDWWDWWDWWDDWD","DWDDDDDWWDDDDDWD","DDWWDDDDDDDDWWDD","DDDDWWWWWWWWDDDD"]
def enc(t): return bytes(sum(code.get(ch,0)<<(6-2*i) for i,ch in enumerate(z)) for z in t)
four=lambda t:[enc([z[a:a+4] for z in t]) for a in(0,4,8,12)]
JET=["WWW.","WW.W","WWWW",".WWW","WW.W","WWW.","W.WW","WWWW",".WWW","WWW.","WWWW","W.WW","WW.W","WWWW","WWW.",".WWW"]
L.ring=[enc(JET[:8]),enc(JET[8:]),b'\1\2\3\4\5\6\7\10',b'\2\2\3\4\5\6\7\10',b'\3\2\3\4\5\6\7\10']+four(SHUT)+four(OPEN)
for y,z in enumerate(SHUT):
    for i,ch in enumerate(z): r(208+i*2,184+y,2,1,{'D':K,'W':W}[ch])
r(208,192,32,8,K); r(212,192,24,8,W); r(214,192,20,8,K); r(216,192,4,8,W)
L.exit=(112,184)
# ---- dishes. plates
for i,y in enumerate(range(104,184,8)):
    a=64+(i%3==1)*8; w=48-(i%3==1)*8-(i%4==2)*8
    r(a,y,w,1,K); r(a,y+1,w,3,W); r(a,y+4,w,1,K); r(a+8,y+5,w-16,2,W); r(a+8,y+7,w-16,1,K); r(a,y,2,5,K); r(a+w-2,y,2,5,K); r(a+6,y+5,2,3,K); r(a+w-8,y+5,2,3,K)
r(64,104,48,8,LG); r(64,104,48,1,K); r(64,105,48,3,W); r(64,108,48,1,K); r(72,109,32,2,W); r(64,104,2,5,K); r(110,104,2,5,K); r(70,109,2,3,K); r(104,109,2,3,K)
L.stand(13,8,14)
# sponge, standing
r(112,144,32,40,K); r(114,145,28,7,G); r(114,152,28,31,Y)
for x,y in ((118,156),(130,160),(122,166),(134,170),(116,174),(128,177),(124,154),(136,180),(118,181)): r(x,y,4,2,O)
for x in range(116,140,8): r(x,147,2,2,K); r(x+4,149,2,2,K)
L.stand(18,14,18)
# pot, red enamel
r(152,104,56,80,K); r(154,105,52,3,W); r(152,108,56,4,K); r(154,112,52,71,R)
r(160,116,2,48,O); r(164,116,2,20,O)
r(152,176,56,1,K); r(154,177,52,5,R)
r(144,120,8,2,K); r(144,120,2,14,K); r(144,132,8,2,K); r(208,120,8,2,K); r(214,120,2,14,K); r(208,132,8,2,K)
FL=["..W..W..",".WWWWWW.","..WYYW..".replace('Y','W'),".WWWWWW.","..W..W.."]
[p.art(x,y,FL,{'W':O}) for x,y in ((172,124),(188,140),(172,156))]
L.stand(13,19,26)
# glass
r(232,96,24,88,LG); r(232,96,24,1,K); r(232,97,24,2,W); r(232,99,24,1,K); r(232,96,2,88,K); r(254,96,2,88,K); r(236,104,2,60,W); r(240,104,2,12,W); r(232,180,24,4,K); r(234,181,20,2,W)
L.stand(12,29,32)
# ---- the jet
for row in (6,7,*range(9,22)):               # row 8 is put in when the tap runs
    for y,z in enumerate(JET[:8] if row%2 else JET[8:]):
        r(216,row*8+y,8,1,LG)
        for i,ch in enumerate(z):
            if ch=='W': r(216+i*2,row*8+y,2,1,W)
# ---- the tap
def tube(x,y,w,h): r(x,y,w,h,K); r(x+2,y+1,w-4,h-2,W)
tube(276,26,14,38); tube(212,24,16,20); tube(216,24,72,11); r(214,30,12,8,W); r(276,30,10,8,W); r(278,33,10,4,W); r(286,28,2,8,W)
r(212,42,16,2,K); r(272,58,22,6,K); r(274,59,18,4,W); r(290,50,6,4,K)
# the handle: behind it the way it looks when the tap is open
HUP=["........KKK.",".......KRRRK",".....KKRRRK.","...KKRRRKK..",".KKRRRKK....","KRRRKK......","KRRK........",".KK........."]
HDN=["............",".KK.........","KRRKKKKKKKK.","KRRRRRRRRRRK","KRRKKKKKKKK.",".KK.........","............","............"]
PLUG=["....KKKK....","...K....K...","...K....K...","....KKKK....",".KKKKKKKKKK.","KRRRRRRRRRRK","KRRRRRRRRRRK",".KKKKKKKKKK."]
bg=lambda z:[t.replace('.','L') for t in z]; key={'K':K,'R':R,'L':LG}
p.art(296,48,bg(HDN),key); L.thing(37,6,bg(HUP),key,2)
r(208,176,24,8,LG); L.thing(26,22,bg(PLUG),key,3)
L.ball(2,4); L.bone(21,9); L.bone(5,21); L.bone(32,21)
# ---- where one can stand, and the walls
L.stand(8,0,6,2); L.stand(8,34,40,2); L.stand(23,0,40,2)
for row in range(9,23): L.stand(row,0,5,3); L.stand(row,35,40,3)
L.rat(130,23,44,228)
L.write(BANDS[1][1:],BANDS[2][1:],(12,8))
