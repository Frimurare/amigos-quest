"""title/end_pic.bin (made by ending.py from the picture) and the texts -> build/endpic.bin, build/ending.inc"""
import font,json; from pack import pack
B='../build/'; d=open('../title/end_pic.bin','rb').read(); assert len(d)==1000+24+1000+24+8000
p=pack(d); open(B+'endpic.bin','wb').write(p); print('picture of the ending',len(p),'bytes')
g=json.load(open('../title/end_glow.json')); by=lambda v:'!byte '+','.join(map(str,v))
def t(s): assert len(s)==40,(len(s),s); return by([font.ORDER.index(c) for c in s])
c=lambda s:s.center(40)
o=f"N_GLOW  = {len(g['pos'])}\ng_pos   {by(g['pos'])}\nglows   "+'\n        '.join(by(x) for x in g['col'])+'\n'
o+=f"t_score {t(' SCORE          BEST '.ljust(40))}\n"
o+=f"t_fire  {t(c('PRESS FIRE TO START AGAIN'))}\nt_found {t(c('YOU FOUND 0 OF 4 BONUS LEVELS'))}\nt_fall  {t(c('YOU FOUND ALL 4 BONUS LEVELS!'))}\nT_FN    = {c('YOU FOUND 0 OF 4 BONUS LEVELS').index('0')}\nt_new   {t(c('NEW HIGH SCORE - WRITE YOUR NAME'))}\nt_how   {t(c('JOYSTICK OR KEYS - FIRE WHEN DONE'))}\n"
o+="t_help  !word t_fire,t_how,t_found,t_new\n"
o+=f"first   {by([1,17]+[27+int(x) for x in '010000']+[font.ORDER.index(x) for x in 'AMIGO   '])}\n"
k="-.!' "; o+=f"N_KEYS  = {len(k)}\nk_pet   {by([ord(x) for x in k])}\nk_chr   {by([font.ORDER.index(x) for x in k])}\n"
open(B+'ending.inc','w').write(o)
