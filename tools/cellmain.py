"""The labels of the main program for src/cellar.asm and src/bed.asm, which are assembled by themselves -> build/cellmain.inc, build/bedmain.inc"""
import re
SRC={'cellmain':('src/cellar.asm','src/ylib.asm','src/night.asm','build/hot.inc','build/drum.inc','build/cell_frames.inc'),
     'bedmain':('src/bed.asm','src/ylib.asm','src/lull.asm','build/lull.inc','build/bed_tiles.inc','build/bed_frames.inc'),
     'livmain':('src/living.asm','src/ylib.asm','src/waltz.asm','build/waltz.inc','build/liv_tiles.inc','build/liv_frames.inc'),
     'offmain':('src/office.asm','src/ylib.asm','build/off_tiles.inc','build/off_frames.inc'),
     'robmain':('src/robot.asm','src/ylib.asm','build/rob_tiles.inc','build/rob_frames.inc'),
     'srvmain':('src/server.asm','src/ylib.asm','src/vlib.asm','build/srv_tiles.inc','build/srv_frames.inc'),
     'birchmain':('src/birch.asm','src/ylib.asm','src/vlib.asm','src/tracks.asm','build/tune_dawn.inc','build/birch_tiles.inc','build/birch_frames.inc'),
     'fridmain':('src/fridge.asm','src/ylib.asm','src/vlib.asm','build/frid_tiles.inc','build/frid_frames.inc'),
     'foodmain':('src/food.asm','src/ylib.asm','src/vlib.asm','build/food_tiles.inc','build/food_frames.inc', 'src/tracks.asm', 'build/tune_noak.inc'),
     'kingmain':('src/king.asm','src/ylib.asm','src/vlib.asm','build/king_tiles.inc','build/king_frames.inc', 'src/tracks.asm', 'build/tune_king.inc', 'build/tune_song.inc'),
     'aquamain':('src/aqua.asm','src/ylib.asm','src/aquatune.asm','build/aquatune.inc','build/aqua_tiles.inc','build/aqua_frames.inc')}
for name,files in SRC.items():
    own={'i','r','c','TR_INS'}        # loop counters
    for f in files: own|=set(re.findall(r'^([A-Za-z_]\w*)',open(f).read(),re.M))
    o=''
    for m in re.finditer(r'^\s*(\w+)\s*=\s*(\S+)',open('build/labels.txt').read(),re.M):
        a=int(m[2].lstrip('$'),16) if m[2].startswith('$') else None
        if m[1] in own or a is None or (0xb000<=a<0xc000 and m[1]!='OVL'): continue
        o+=f'{m[1]} = {m[2]}\n'
    open(f'build/{name}.inc','w').write(o)
