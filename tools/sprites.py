"""Two-layer sprites: a hires black sprite on top of a multicolor sprite (white, pink, own colour).
One letter = one hires pixel: # black, w white, p pink, g own colour, o outline (dark levels only), . transparent.
In the multicolor layer pixels go in pairs (even+odd column); black covers, so only other colours must agree."""
import math
from PIL import Image
from c64pic import PAL
def norm(rows):
    rows=[r[:24].ljust(24,'.') for r in rows]; assert len(rows)==21,len(rows); return rows
HEAD=["...........##.....##....",
      "..........####...####...",
      "..........#pp##..#pp#...",
      "..........#pp##..#pp#...",
      "..........##pp#####p#...",
      "..........############..",
      ".........##############.",
      ".........####ww####ww##.",
      ".........####w#####w###.",
      ".........######gggg####."]
BODY=["..############gg##gg###.",
      ".#############gg##gg###.",
      "#############ggggggggg#.",
      "##############ggppppg#..",
      "##############wwpp####..",
      "##############wwwwww#..."]
L={'stand':[".###################....",".######....#########....",".#####......###.###.....",".###.##.....###.###.....",".####.##....####.###...."],
 'run1': [".###################....","########...##########...","####.###....####.####...","###...###...###....###..","####...###..####....####"],
 'run2': [".###################....",".#######...##########...","..#######...#######.....","...###.##....###.##.....","...####.##...####.##...."],
 'run3': [".###################....","..######....########....","...#####.....######.....","...#####.....#####......","....#####.....#####....."],
 'run4': [".###################....",".########..##########...","..###.###..###..####....",".###...##.###....###....",".####..#######...####..."]}
F={k:HEAD+BODY+v for k,v in L.items()}
B0=".###################...."      # the legs turn like propellers
for n,v in enumerate((["....###........###......","....###........###......","....###........###......","...####.......####......"],
    ["..###........###........","....###........###......","......##.........##.....",".......##.........##...."],
    ["#########..##########...",".#######....########....","........................","........................"],
    ["......###........###....","....###........###......","...##.........##........","..##.........##........."])): F['swim%d'%(n+1)]=HEAD+BODY+[B0]+v
F['jump']=HEAD+BODY+[".####################...","######.....##########...","###...........###..####.","##.................####.","........................"]
F['bark']=norm(F['stand'])
F['bark'][8:15]=[".........####w#gg##w###.","..########.###gg##gg###.",".#############gggggggg#.","#############g########g#","#############g##pppp##g#","#############g##pppp##g#","##############gggggggg.."]
SLEEP=["............##.....##...","...........#pp#...#pp#..","..#######..#pp######p#..",".#####################..",
 "#######################.","############gg####gg###.","#######################.","##############gggg#####.","############gggg##gg####","############gggg##gg####","############ggggpppp####","########################"]
F['sleep1']=["."*24]*9+SLEEP
F['sleep2']=["."*24]*8+["............##.....##...","....####...#pp#...#pp#..","..########.#pp######p#.."]+SLEEP[3:4]+SLEEP[3:]
F['fart']=norm(F['stand'])
F['fart'][7:9]=[".........##############.",".........###gggg##gggg#."]      # eyes shut, very pleased
M={}
M['mouse1']=["........................"]*10+[
 "..............gg........",".............gppg.......",
 "......ggggggggppgggg....","....gggggggggggggggggg..","...ggggggggggggggg##gg..","..gggggggggggggggg##gggg","..ggggggggggggggggggggpp",
 "pp..ggggggggggggggggww..","ppppggwwwwwwwwwwggww....","....gggg......gggg......","....gggggg....gggggg...."]
M['mouse2']=M['mouse1'][:17]+[
 "....ggggggggggggggggww..","ppppggwwwwwwwwwwggww....","pp....gggg..gggg........","......gggggg..gggg......"]
W2=lambda rows:[''.join(c*2 for c in r) for r in rows]     # drawn in double pixels
CLOUD=W2(["............"]*3+[".....gg.....","...ggggg....","..gwwgggg...",".gwwgggwgg..",".gwggggwwgg.","gggggggggggg","gwggggwggggg","gggggggwwggg",".gggggggggg.","ggwggggggwgg","ggggggwggggg",".gggggwwggg.","..gggggggg..","...gg.ggg..."]+["............"]*4)
PUFF=W2(["............"]*4+["..g.....g...","....gg......",".g.gwgg..g..","..gggggw....","...gggggg...","g.ggg.ggg.gg","..gwgggg.g..","...ggwggg...",".g..ggggg...","...g.gg..g..",".....g......"]+["............"]*6)
def flip(rows): return [r[::-1] for r in rows]
def black(rows): return [sum((r[B*8+b]=='#')<<(7-b) for b in range(8)) for r in rows for B in range(3)]
def edge(rows):  # black outline around a light animal
    r=[list(x) for x in rows]
    for y in range(21):
        for x in range(24):
            if rows[y][x]=='.' and any(0<=y+j<21 and 0<=x+i<24 and rows[y+j][x+i] not in '.#' for i,j in((0,1),(0,-1),(1,0),(-1,0))): r[y][x]='#'
    return [''.join(x) for x in r]
CODE={'w':1,'g':2,'o':2,'p':3}     # 01 = $D025 white, 10 = sprite colour, 11 = $D026 pink
def multi(rows,name=''):
    o=[]
    for y,r in enumerate(rows):
        for B in range(3):
            v=0
            for i in range(4):
                p=r[B*8+i*2:B*8+i*2+2]; c={x for x in p if x in CODE}
                if len(c)>1: raise SystemExit(f'{name} row {y} col {B*8+i*2}: two colours {p}'); c={sorted(c)[0]}
                if c: v|=CODE[c.pop()]<<(6-2*i)
            o.append(v)
    return o
SHEET=[]
for k,v in F.items(): SHEET.append((k,norm(v),15))
for k,v in M.items(): SHEET.append((k,edge(norm(v)),12))
dead=[r for r in edge(norm(M['mouse1']))[::-1]]
while dead[-1].strip('.')=='': dead=[dead.pop()]+dead     # on its back, down on the floor
SHEET.append(('mousedead',dead,12))
FISH=["..............gg........","..........gggggggg......","gg....gggggggggggggg....","gggg..ggggggggggggggg...","..ggggggggggggggg##ggg..","..ggggwwggwwggwwggggggg.","..ggggwwwwwwwwwwwwwwgg..","gggg..wwwwwwwwwwwwww....","gg......wwwwwwwwww......","..........gg............"]
FISH2=["..............gg........","..........gggggggg......","......gggggggggggggg....","..gg..ggggggggggggggg...","..ggggggggggggggg##ggg..","..ggggwwggwwggwwggggggg.","..ggggwwwwwwwwwwwwwwgg..","..gg..wwwwwwwwwwwwww....","........wwwwwwwwww......","..........gg............"]
for k,v in (('fish1',FISH),('fish2',FISH2),('fishdead',FISH[::-1])): SHEET.append((k,edge(norm(["."*24]*6+v+["."*24]*5)),14))
CRAB=["..ww................ww..".replace('w','g'),".gggg..............gggg.","gg..gg............gg..gg","gg..gg...##..##...gg..gg","gggggg..wwww..wwww..gggggg"[:24],".gggg...w##w..w##w..gggg"[:24],"..gg....wwww..wwww..gg..","..gggg...##....##.gggg..","....gg.gggggggggg.gg....","....gggggggggggggggg....","...gggggggggggggggggg...",
 "..gggggggggggggggggggg..","..ggggpp##pppp##ppgggg..","..gggggg########gggggg..","...gggggggggggggggggg...","....gggggggggggggggg...."]
LEG1=[".gg.gg..gggggggg..gg.gg.","gg..gg............gg..gg","gg...gg..........gg...gg"]
LEG2=["..gg.gg.gggggggg.gg.gg..",".gg..gg..........gg..gg.",".gg.gg............gg.gg."]
SHEET.append(('crab1',norm(["."*24]*2+CRAB+LEG1),2)); SHEET.append(('crab2',norm(["."*24]*2+CRAB+LEG2),2)); SHEET.append(('crabdead',norm(["."*24]*2+(CRAB+LEG1)[::-1]),2))
# the big rat: two sprites side by side, rata = the left one, ratb = the right one. One letter = two pixels
RAT=["........................","...............pp.......","......ggggg...gppg.gg...","....gggggggggggppggggg..","...gggggggggggggpgggggg.","..gggggggggggggggggKggg.","..gggggggggggggggggKgggp",
 ".ggggggggggggggggggggggp",".gggggggggggggggggggggg.","pggggggggggggggggggwKw..","pggggggggggggggggggwKw..","pgggggggggggggwwggg.....","pggggggwwwwwwwwwwg......","p.ggggwwwwwwwwwwgg......"]
RL1=["pp.gggg.......ggg.......",".p..ggg.......gg........",".pp..gg........gg.......","..p..ppp.......ppp......","..pp...................."]
RL2=["pp..gggg.....gggg.......",".p...ggg......ggg.......","pp..gg........gg........","p...ppp.......ppp.......","pp......................"]
def wide(rows): return [''.join(('#' if c=='K' else c)*2 for c in z) for z in rows]
def edge48(rows):
    o=[list(z) for z in rows]
    for y in range(21):
        for x in range(48):
            if rows[y][x]=='.' and any(0<=y+j<21 and 0<=x+i<48 and rows[y+j][x+i] not in '.#' for i,j in((0,1),(0,-1),(1,0),(-1,0))): o[y][x]='#'
    return [''.join(z) for z in o]
LEFT={}
RATS=[('1',edge48(wide(["."*24]*2+RAT+RL1))),('2',edge48(wide(["."*24]*2+RAT+RL2)))]; RATS.append(('dead',RATS[0][1][::-1]))
for half in 'ab':
    for k,v in RATS:
        n='rat'+half+k; m=[z[::-1] for z in v]; a,b=(0,24) if half=='a' else (24,48)
        SHEET.append((n,[z[a:b] for z in v],9)); LEFT[n]=[z[a:b] for z in m]
# the snowblower, 48 pixels wide as well: blowa = left half, blowb = right half, frame 2 where the left-facing one would be
BLOW=["................ggg.....","...............ggggg....",".KKK..........ggg.K.....","KK.KK.........gg........","...KgggK......gg........","...KgwgK......gg........","....KKKK......gg........",
 ".....KK..KKKK.gg........","......KKgggggggggggggggg","......KKgwwggggggggggggg","......KKgwwggggggggggggg",".......KKKKKKKggggKKKKKg",".......KwKKwKKgggKwKwKwK",".......KKKKKKKgggKKwKwKK",
 "....KKKKKKKKKKgggKwKwKwK","...KKwKKwKKwKKgggKKwKwKK","...KwwKKwKKwwKgggKwKwKwK","...KKwKKwKKwKKgggKKwKwKK","....KKKKKKKKKKggggKKKKKg","..............gggggggggg","...............KKKKKKKKK"]
def turn(rows):
    o=list(rows)
    for y in range(12,18): o[y]=o[y][:18]+{'wKwKw':'KwKwK','KwKwK':'wKwKw'}[o[y][18:23]]+o[y][23]
    o[15]=o[15][:3]+'KwKKwKKwKKK'+o[15][14:]; o[16]=o[16][:3]+'KwwKwKwKKwK'+o[16][14:]; o[17]=o[17][:3]+'KKKwKKwKKwK'+o[17][14:]
    return o
B1,B2=(edge48(wide(z)) for z in (BLOW,turn(BLOW)))
for n,a,b in (('blowa',0,24),('blowb',24,48)): SHEET.append((n,[z[a:b] for z in B1],8)); LEFT[n]=[z[a:b] for z in B2]
for k,v in (('cloud',CLOUD),('puff',PUFF)): SHEET.append((k,norm(v),13))
# the uninvited: a wasp in the kitchen, a fox in the garage, bacteria in the pipes. They cannot be killed, only stunned
WASP=[".wwww..www..","..wwwwwww...","...wwwww.gg.","..gKgKgKgggg",".ggKgKgKggKK","KggKgKgKggKK","..gKgKgKgggg","...gKgKg.gg.","....K.K..K.."]
WASP2=["............","wwwwwwwww...",".wwwwwww.gg."]+WASP[3:8]+["...K.K..K..."]
FOX=["........g..g","........gg.g","ww......gggg","wwg....ggKgK",".ggg...ggggg",".ggg..ggwwwK","..gggggggww.","..gggggggg..","...gggggww.."]
FL1=["..gggggggg..",".ggg....ggg.","KKg......gKK"]
FL2=["...gggggg...","....gg.gg...","....KK.KK..."]
BACT=["..g..gg...g.","...gggggg.g.","g.gggggggg..",".ggwwggwwgg.",".ggwKggwKggg","gggggggggg..",".gggKKKKggg.",".ggppggggg..","..ggppggg.g.",".g.gggggg...","....g..g...."]
BACT2=[".g...gg..g..",".g.gggggg...","..gggggggg.g",".ggwwggwwgg.","gggwKggwKgg.",".gggggggggg.","ggggKKKKggg.",".gggggppgg.g","..gggppgg...","...gggggg.g.","..g..g......"]
CAT=[".......g...g","w......gg.gg","gg.....ggggg",".g.....gKgKg",".g.....ggppg",".gg.....gwwg","..gKgKgKgggw","..gKgKgKggww","..ggggggggw.","..gggwwwggg."]
CL1=[".ggg....ggg.","ggg......ggg","ww........ww"]
CL2=["...ggggggg..","....gg.gg...","....ww.ww..."]
CAT3=["....g...g.ww","w...gg.gg.gg","gg..ggggg.gg",".g..gKgKg.gg",".g..gKKKg.gg",".gg.gpppgggg","..gKggwwggg.","..gKgKgggg..","..ggggggww..","..gggwwwggg.",".ggg....gg..",".gg.....gg..",".www....www."]     # a paw in the air
SPID=["K..K....K..K",".K..KKKK..K.","..KKKggKKK..","K..KggggK..K",".KKKgKKgKKK.","...KggggK...","KKKwKKwKKKKK"[:12],".K.KwKwK..K.","K...KKKK...K"]
SPID2=[".K.K....K.K.","K...KKKK...K",".KKKKggKKKK.","...KggggK...","KKKKgKKgKKKK","K..KggggK..K","..KwKKwKKK..",".K.KwKwK.K..",".K..KKKK..K."]
def put(rows,top): return edge(norm(["."*24]*top+wide(rows)+["."*24]*(21-top-len(rows))))
for k,v,top,c in (('wasp1',WASP,6,7),('wasp2',WASP2,6,7),('fox1',FOX+FL1,9,8),('fox2',FOX+FL2,9,8),('bact1',BACT,5,5),('bact2',BACT2,5,5),('cat1',CAT+CL1,8,15),('cat2',CAT+CL2,8,15),('cat3',CAT3,8,15),('spider',SPID,5,2)): SHEET.append((k,put(v,top),c))
LEFT['spider']=put(SPID2,5)
STAR=["..#..","..#..","#####",".###.",".#.#."]
def stars(f):                                   # three stars that go round a dizzy head, one hires sprite
    g=[[0]*24 for _ in range(21)]
    for i in range(3):
        t=math.radians(120*i+30*f); X=round(9.5+9.5*math.cos(t)); Y=round(4+4*math.sin(t))
        for y,z in enumerate(STAR):
            for x,ch in enumerate(z):
                if ch=='#': g[Y+y][X+x]=1
    return [sum(z[B*8+b]<<(7-b) for b in range(8)) for z in g for B in range(3)]
def sparks(f):                                  # round an angry crab: rays that jump about, hires, shown at double size
    g=[[0]*24 for _ in range(21)]
    for i in range(9):
        t=math.radians(40*i+17*f+(i*7+f*5)%4*6); a=.70+.10*((i+f)%3); 
        for k in range(3+(i+f)%2):
            q=a+k*.09; X=round(11.5+11.5*min(q,1)*math.cos(t+(k%2)*.16)); Y=round(10+10*min(q,1)*math.sin(t+(k%2)*.16)); g[Y][X]=1
    return [sum(z[B*8+b]<<(7-b) for b in range(8)) for z in g for B in range(3)]
GEM=["..gggggg....",".gwwgwgpg...","gwwgwwgppg..","gggggggggg..",".gwwgwgpg...","..gwgwgg....","...gwgg.....","....gg......"]
GEM2=["..gggggg....",".gwwwwgpg...","gwwwwgwwpg..","gggggggggg..",".gpwwgwwg...","..gpgwwg....","...gpwg.....","....gg......"]
def gem(rows): return multi([z.ljust(24,'.') for z in (''.join(c*2 for c in r) for r in rows)]+["."*24]*(21-len(rows)),'gem')
def preview(path,bg=4,z=8):
    n=len(SHEET); im=Image.new('RGB',(26*7,24*((n+6)//7)),PAL[bg])
    for i,(k,r,own) in enumerate(SHEET):
        k1,m1=black(r),multi(r,k)            # from the real sprite bytes
        for y in range(21):
            for x in range(24):
                B=y*3+x//8; m=m1[B]>>(6-(x%8)//2*2)&3
                c=0 if k1[B]>>(7-x%8)&1 else {0:None,1:1,2:own,3:10}[m]
                if c is not None: im.putpixel((i%7*26+1+x,i//7*24+1+y),PAL[c])
    im.resize((im.width*z,im.height*z),0).save(path)
if __name__=='__main__':
    for k,r,_ in SHEET: multi(r,k)
    preview('../build/sprites.png')
    # frame n: right black, right multi, left black, left multi -> 4 x 64 bytes, load at $5000
    b=b''
    for k,r,_ in SHEET:
        for q in (r,LEFT.get(k) or flip(r)): b+=bytes(black(q)+[0])+bytes(multi(q,k)+[0])
    for f in range(4): b+=bytes(stars(f)+[0])
    for f in range(4): b+=bytes(sparks(f)+[0])
    for f in (GEM,GEM2,GEM,GEM2): b+=bytes(gem(f)+[0])
    open('../build/sprites.bin','wb').write(b)
    open('../build/frames.inc','w').write(''.join(f'F_{k.upper()} = {i*4+64}\n' for i,(k,_,_) in enumerate(SHEET))+f'F_STARS = {len(SHEET)*4+64}\nF_SPARKS = {len(SHEET)*4+68}\nF_GEM = {len(SHEET)*4+72}\n')
