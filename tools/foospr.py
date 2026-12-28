"""Sprites of the food cellar: a cork, the ghost of the bottle: comes, hides its eyes, is blown away"""
from newlev import *
S=Sheet()
S.one('CORK',[["....ggg.....","...gwwgg....","...gwggg....","...ggggg....","....ggg.....","............","............","............"],["............","...gggg.....","..gwwggg....","..gggggg....","...gggg.....","............","............","............"]],8)
G1=["....wwww....","..wwwwwwww..",".wwwwwwwwww.",".wggwwwggww.",".wggwwwggww.","wwwwwwwwwwww","wwwwwppwwwww",".wwwwppwwww.",".wwwwwwwwww.",".wwwwwwwwww.",".wwwwwwwwww.","..wwwwwwww..","..wwwwwww...","...wwwww....","....www.....","......ww...."]
G2=G1[:10]+[".wwwwwwwwww.","..wwwwwwww..","...wwwwwww..","....wwwww...",".....www....","....ww......"]
G3=G1[:2]+[".wwwwwwwwww.",".wwwwwwwwww.",".wggwwwggww.","gwwgwwgwwggw".replace('g','g'),"gwwggwgwwggw","wggwwwwggwww",".wwwwwwwwww.",".wwwwwwwwww."]+G1[10:]
S.one('GHOST',[G1,G2,flip(G1),flip(G2),G3],6)
if __name__=='__main__': sprites_out(S.f,S.n,'food',15,S.c)
