"""Sprites of the server corner: a bug (real one, six legs), on its back, and a plug to carry"""
from newlev import *
S=Sheet()
BUG1=["...................#..#.","...................#.#..","......########....####..","....##gg#ggggg##.######.","...#gggg#gwwgggg########",
      "..#ggggg#ggggggg#####w##","..#ggggg#gggggggg#######","...##############..##...","...#..#....#..#..##.....","..#...#...#....#........"]
BUG2=["....................#.#.","...................##...","......########....####..","....##gg#ggggg##.######.","...#gggg#gwwgggg########",
      "..#ggggg#ggggggg#####w##","..#ggggg#gggggggg#######","...##############..##...","....#.#....#.#....##....","....#..#....#.#........."]
def even(rows): return rows
BACK1=["....#...#.....#...#.....","....##..##...##..##.....","...##############..##...","..#gggggggggggggg#######","..#ggwwggggggwwgg#####w#","...#gggggggggggg########","....############..#####."]
BACK2=["...#....#.....#....#....","...##..##....##....##...","...##############..##...","..#gggggggggggggg#######","..#ggwwggggggwwgg#####w#","...#gggggggggggg########","....############..#####."]
def fixp(rows):                                      # every pair of coloured pixels gets one colour
    o=[]
    for z in rows:
        z=list(z.ljust(24,'.'))
        for i in range(0,24,2):
            a,b=z[i],z[i+1]; c=[q for q in (a,b) if q in 'wgp']
            if len(set(c))>1: z[i]=z[i+1]=c[0]
        o.append(''.join(z))
    return o
S.two('BUG',[fixp(z) for z in (BUG1,BUG2,flip(BUG1),flip(BUG2),BACK1,BACK2)],5)
PL=["............","............","gggggg......","gwwggggg....","gwwggggggggg","gwwggggg....","gggggg......"]+["............"]*5
S.one('PLUG',[PL,flip(PL)],7)
if __name__=='__main__': sprites_out(S.f,S.n,'srv',15,S.c)
