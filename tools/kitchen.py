"""Level 1, The Kitchen. Drawn from scratch in C64 pixels; run -> build/kitchen.png and build/kitchen.bin parts."""
from c64pic import Pic
from level import *
#            row  d021 d022 d023
BANDS=[(0,K,DG,O),(2,P,K,O),(23,LG,K,DG)]
p=Pic(BANDS,hires_rows=(0,1)); L=Level(p,1,'kitchen')
def door(x,y,w,h,knob):
    p.rect(x,y,w,h,O); p.rect(x,y,w,1,Y); p.rect(x,y,2,h,Y)
    p.rect(x+w-2,y,2,h,K); p.rect(x,y+h-1,w,1,K)
    p.rect(x+6,y+5,w-14,1,K); p.rect(x+6,y+5,2,h-11,K); p.rect(x+6,y+h-7,w-14,1,Y); p.rect(x+w-10,y+5,2,h-12,Y)
    if knob: p.rect(x+(w-6 if knob>0 else 2),y+h//2-3,2,6,K)
# hud separator
p.rect(0,16,320,2,K)
# window, cols 1-11, rows 5-12
p.rect(8,40,88,64,W); p.rect(8,40,88,1,K); p.rect(8,40,2,64,K); p.rect(94,40,2,64,K)
for x in (16,56):
    for y,h in ((48,24),(80,24)):
        p.rect(x,y,32,h,B); p.rect(x,y,32,1,K); p.rect(x,y,2,h,K)
# low evening sun, fir trees and the hedge outside
for y,(a,w) in enumerate(((4,8),(2,12),(2,12))+((0,16),)*6+((2,12),(2,12),(4,8))): p.rect(70+a,54+y,w,1,O)
for x0 in (18,24,68,74,78):
    if x0>=56: x0+=2
    for y in range(8): p.rect(x0+(6-y)//2*2 if y<6 else x0,88+y,2+(y//2)*4 if y<6 else 8,1,K)
for x in (16,56):
    p.rect(x,96,32,8,G); p.rect(x,96,2,8,K); p.rect(x,96,32,1,K)
    for i in range(0,30,4): p.rect(x+2+i,97+(i//4)%2*3,2,1,K)
# sill
p.rect(0,104,104,8,W); p.rect(0,104,104,1,K); p.rect(0,109,104,1,K); p.rect(0,110,104,2,P)
# plant on the sill, cols 5-7
LEAF=["KKGGKKKKGGKK","KGGGGKKGGGGK","KGGGGGKGGGGK","GGKGGGGGGKGG","GGGKGGGGKGGG","KGGGKGGKGGGK","KKGGGKKGGGKK","GGKKGGGGKKGG",
"GGGGKGGKGGGG","KGGGGKKGGGGK","GKKGGGGGGKKG","GGGKKGGKKGGG","KGGGGKKGGGGK","KKKGGGGGGKKK","KKKKKGGKKKKK","KKKKKGGKKKKK"]
p.rect(40,72,24,16,K); p.art(40,72,LEAF,{'G':G,'K':K})
p.rect(40,88,24,16,K); p.rect(40,88,24,1,K)
p.rect(40,89,24,4,R); p.rect(42,89,2,3,O); p.rect(40,93,24,1,K)
p.rect(42,94,20,10,R); p.rect(44,95,2,7,O); p.rect(40,94,2,10,K);p.rect(62,94,2,10,K); p.rect(42,102,2,2,K);p.rect(60,102,2,2,K)
# upper cabinets, cols 15-39, rows 2-7
p.rect(118,16,2,48,K)
for i in range(5): door(120+i*40,16,40,46,(1,-1,1,-1,1)[i])
p.rect(118,62,202,2,K)
for x in range(120,320,4): p.rect(x,64,2,1,K)
for x in range(122,320,4): p.rect(x,65,2,1,K)
# shelves (one-way platforms), row 12
def shelf(c0,c1):
    x,w=c0*8,(c1-c0)*8
    p.rect(x,96,w,1,K); p.rect(x,97,w,2,Y); p.rect(x,99,w,3,O); p.rect(x,102,w,1,K)
    p.rect(x,96,2,7,K); p.rect(x+w-2,96,2,7,K)
    for c in (c0+1,c1-2):       # brackets
        p.rect(c*8+2,103,4,1,K); p.rect(c*8+2,104,4,5,K); p.rect(c*8+2,109,2,3,K)
shelf(19,29); shelf(32,40)
# counter, cols 13-39, rows 17-22
p.rect(104,136,216,1,K); p.rect(104,137,216,2,Y); p.rect(104,139,216,3,O); p.rect(104,142,216,2,K)
p.rect(104,136,2,48,K)
for x,w,k in ((106,30,1),(136,40,-1),(224,40,1),(264,56,0)):
    if w==56: continue
    door(x if x>106 else 106,144,w,37,k)
p.rect(104,181,216,3,K)
# tap and sink over the counter
TAP=["...KKKKKK...","..KWWWWWWK..",".KWWKKKKWWK.",".KWK....KWK.",".KWK....KWK.",".KWK....KKK.",".KWK........",".KWK........"]
p.art(160,120,TAP,{'K':K,'W':W})
p.rect(152,128,48,8,P); p.rect(162,128,2,6,K);p.rect(164,128,2,6,W);p.rect(166,128,2,6,K)
p.rect(160,133,10,1,K); p.rect(156,134,18,2,W); p.rect(154,134,2,2,K); p.rect(174,134,2,2,K)
p.rect(176,130,8,1,K); p.rect(178,131,4,5,W); p.rect(176,131,2,5,K); p.rect(182,131,2,5,K)
p.rect(144,136,56,8,W); p.rect(144,136,56,1,K); p.rect(144,143,56,1,K); p.rect(144,136,2,8,K); p.rect(198,136,2,8,K)
# door behind the towel, towel cols 22-24
door(176,144,48,37,1)
for j in range(24):
    for i in range(12):
        p.rect(184+i*2,144+j,2,1, O if ((i//2)+(j//3))%2 else W)
p.rect(184,144,2,24,K); p.rect(206,144,2,24,K); p.rect(184,167,24,1,K)
# oven, cols 33-39: white, so that a black dog shows up in front of it
p.rect(264,144,56,37,W); p.rect(264,144,2,37,K); p.rect(264,151,56,1,K)
for c in (34,35,36,37,38): p.rect(c*8+2,146,4,3,K)
p.rect(272,154,40,1,K); p.rect(272,156,40,1,K)
p.rect(272,160,40,16,O); p.rect(272,160,40,1,K); p.rect(272,175,40,1,K); p.rect(272,160,2,16,K); p.rect(310,160,2,16,K)
p.rect(274,166,36,1,K); p.rect(274,170,36,1,K)
for i in range(5): p.rect(278+i*6,172+(i&1),4,2,Y)
p.rect(264,180,56,1,K)
# skirting board on the left wall, row 22
p.rect(0,176,104,1,K); p.rect(0,177,104,6,W); p.rect(0,183,104,1,K)
# Amigo's bowl on the floor, cols 1-4
p.rect(8,176,32,8,R); p.rect(8,176,32,1,K); p.rect(8,183,32,1,K); p.rect(8,176,2,8,K); p.rect(38,176,2,8,K)
p.rect(12,177,24,1,O); p.rect(10,178,28,1,K); p.rect(16,180,16,2,O)
# checkered floor, rows 23-24
p.rect(0,184,320,1,K)
for c in range(20):
    p.rect(c*16+(0),185,8,7,W); p.rect(c*16+8,192,8,8,W); p.rect(c*16+8,191,8,1,DG); p.rect(c*16,199,8,1,DG)
L.bone(27,10); L.bone(35,10); L.ball(30,16)
L.stand(12,19,29); L.stand(12,32,40); L.stand(13,0,13); L.stand(17,13,40); L.stand(23,0,40,2)
L.mouse(200,12,152,208); L.mouse(200,23,110,290)
L.guest=1; L.mux=200; L.slots=[2,10,4,8]; L.guests=[(60,54,4,290,0),(-24,163,0,0,0)]      # the wasp, above the mouse on the floor, and the cat
# the cupboard to the left when it is open: the door is swung out to the left edge, dark inside, a shelf with a jar
import copy
q=Pic.__new__(Pic); q.__dict__=copy.deepcopy(p.__dict__); q0=p; p=q
p.rect(120,16,40,46,K); p.rect(120,16,40,1,Y); p.rect(120,16,8,46,O); p.rect(120,16,2,46,Y); p.rect(126,17,2,45,K); p.rect(122,24,2,30,K)
p.rect(128,44,32,2,O); p.rect(128,60,32,2,O); p.rect(156,17,4,43,O); p.rect(156,17,2,43,K)
L.open=[[[p.p[r*8+y][x] for x in range(c*8,c*8+8)] for y in range(8)] for r in range(2,8) for c in range(15,20)]; p=q0
L.write(BANDS[1][1:],BANDS[2][1:],(50,23))
