"""Sprites of the refrigerator: mould that sleeps in the light and wakes up in the dark, an egg that rolls, a broken one"""
from newlev import *
from srvspr import fixp
S=Sheet()
def mould(eyes,k):
    z=["......##..####..##......","....##gg##gggg##gg##....","...#gggggggggggggggg#...","..#gggggggggggggggggg#..",".#gggggggggggggggggggg#.",".#gggggggggggggggggggg#.","#gggggggggggggggggggggg#","#gggggggggggggggggggggg#",
       "#gggggggggggggggggggggg#","#gggggggggggggggggggggg#",".#gggggggggggggggggggg#.","..####################.."]
    z=[list(r) for r in z]
    for x in (6,14):
        if eyes: 
            for y in (3,4,5,6): z[y][x]=z[y][x+1]=z[y][x+2]=z[y][x+3]='w'
            for y in (4,5): z[y][x+2-k*2]=z[y][x+3-k*2]='#'
        else: 
            for i in range(4): z[5][x+i]='#'
    if eyes: 
        for x in range(6,18): z[8][x]='#'
        for x in (8,12,16): z[8+k][x-(x==16)*2]='w'; z[8+k][x+1-(x==16)*2]='w'
    else: z[8][10]=z[8][11]=z[8][12]=z[8][13]='#'
    for i,x in enumerate((3,8,15,20)):               # spores
        if (i+k)%2: z[1][x]='#' if z[1][x]=='.' else z[1][x]
    return fixp([''.join(r) for r in z])
S.two('MOULD',[mould(0,0),mould(1,0),mould(1,1)],5)
E1=["....gggg....","...gwwggg...","..gwwggggg..","..gwggggggg.","..ggggggggg.","..ggggggggg.","...ggggggg..","....ggggg..."]
E2=["............","...ggggg....","..gwwgggggg.",".gwwggggggg.",".gwgggggggg.",".gggggggggg.","..gggggggg..","....gggg...."]
E3=["....ggggg...","...ggggggg..","..ggggggwgg.","..ggggggwwg.",".gggggggwg..","..ggggggg...","...gggggg...","....gggg...."]
S.one('EGG',[E1,E2,E3],8)
S.one('SPLAT',[["............","............","............","..w......w..","...www..w...",".wwwwwwwwww.","wwwwggggwwww",".wwwggggwww."]],7)
if __name__=='__main__': sprites_out(S.f,S.n,'frid',3,S.c)
