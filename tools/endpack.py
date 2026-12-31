"""title/end_pic.bin (made by ending.py from the picture) and the texts -> build/endpic.bin, build/ending.inc; the texts of the game over -> build/over.inc; the list of the best
scores -> build/hiscore.inc, build/hi.bin"""
import font,json; from pack import pack
B='../build/'; d=open('../title/end_pic.bin','rb').read(); assert len(d)==1000+24+1000+24+8000
p=pack(d); open(B+'endpic.bin','wb').write(p); print('picture of the ending',len(p),'bytes')
g=json.load(open('../title/end_glow.json')); by=lambda v:'!byte '+','.join(map(str,v))
def t(s): assert len(s)==40,(len(s),s); return by([font.ORDER.index(c) for c in s])
c=lambda s:s.center(40)
o=f"N_GLOW  = {len(g['pos'])}\ng_pos   {by(g['pos'])}\nglows   "+'\n        '.join(by(x) for x in g['col'])+'\n'
T=lambda s: [font.ORDER.index(c) for c in s]
SC=' SCORE          BEST '.ljust(40); FIRE=c('PRESS FIRE TO GO TO MAIN MENU'); NEW=c('NEW HIGH SCORE - WRITE YOUR NAME'); k="-.!' "
common=f"t_score {t(SC)}\nT_BEST  = {SC.index('BEST')}\nt_no    {by(T('NO '))}\nt_fire  {t(FIRE)}\nt_new   {t(NEW)}\nt_how   {t(c('JOYSTICK OR KEYS - FIRE WHEN DONE'))}\nt_save  {t(c('ONE MOMENT - THE SCORE GOES TO THE DISK'))}\nt_empty !fill 40,0\n"
common+="t_help  !word t_fire,t_how,t_found,t_new\n"+f"first   {by([1,17]+[27+int(x) for x in '010000']+T('AMIGO   '))}\n"+f"N_KEYS  = {len(k)}\nk_pet   {by([ord(x) for x in k])}\nk_chr   {by(T(k))}\n"
F='YOU FOUND 0 OF 4 BONUS LEVELS'; o+=common+f"t_found {t(c(F))}\nt_fall  {t(c('YOU FOUND ALL 4 BONUS LEVELS!'))}\nT_FN    = {c(F).index('0')}\n"
open(B+'ending.inc','w').write(o)
F='YOU REACHED LEVEL 00 OF 29'; open(B+'over.inc','w').write(common+f"t_found {t(c(F))}\nT_FN    = {c(F).index('00')}\n")
# the list
LIST=[('010000','AMIGO'),('008000','MANVARG'),('006000','BULLDOG'),('004000','THE CAT'),('002000','A MOUSE')]
d=[1,17]+[v for n,w in LIST for v in [27+int(x) for x in n]+T(w.ljust(8))]; assert len(d)==72
open(B+'hiscore.inc','w').write('hs_def  '+by(d)+'\n'); open(B+'hi.bin','wb').write(bytes(d))
bone='<'+'>'
P=[(1,14,0x76,'HIGH SCORES'),(3,2,0x16,(bone+' ')*12),(5,6,0xe6,'NO'),(5,11,0xe6,'NAME'),(5,27,0xe6,'POINTS'),(21,2,0x16,(bone+' ')*12),(23,1,0xe6,'H = BACK'),(23,27,0xe6,'FIRE = START')]
o='hfont   '+'\n        '.join(by(g) for g in font.CHARS)+'\nhs_page '+'\n        '.join(by([r,x,k,*T(z.rstrip()),255]) for r,x,k,z in P)+'\n        !byte 254\n'
open(B+'hspage.inc','w').write(o)
