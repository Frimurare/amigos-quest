#!/bin/sh
# Pictures -> level and sprite files -> program -> amigo.d64
set -e
cd "$(dirname "$0")"
mkdir -p build
rm -f build/amigo.prg amigo.d64            # never test an old disk after a failed build
${ACME:-$HOME/bin/acme} title/blues_ovl.asm
(cd tools && python3 sprites.py && python3 help.py && python3 kitchen.py && python3 sink.py && python3 carport.py && python3 garage.py && python3 hottub.py && python3 pipes.py && python3 snow.py && python3 yard.py && python3 yardspr.py && python3 cellspr.py && python3 cellar.py && python3 hot.py && python3 bed.py && python3 bedspr.py && python3 lull.py && python3 living.py && python3 livspr.py && python3 waltz.py && python3 office.py && python3 offspr.py && python3 aqua.py && python3 aquaspr.py && python3 aquatune.py && python3 robot.py && python3 robspr.py && python3 server.py && python3 srvspr.py && python3 tracks.py && python3 birch.py && python3 birspr.py && python3 fridge.py && python3 frispr.py && python3 food.py && python3 foospr.py && python3 king.py && python3 kinspr.py && python3 conserv.py && python3 music.py && python3 stroll.py && python3 paws.py && python3 doom.py && python3 night.py && python3 sfx.py && python3 face.py && python3 pack.py && python3 skeleton.py && python3 danse.py && python3 endpack.py)
${ACME:-$HOME/bin/acme} $ACMEFLAGS -l build/labels.txt src/main.asm
python3 tools/split.py
python3 tools/cellmain.py
${ACME:-$HOME/bin/acme} -l build/cellar.txt src/cellar.asm
python3 -c "b=open('build/cellar.bin','rb').read(); open('build/cellar2.bin','wb').write(b[0x1900:]); open('build/cellar.bin','wb').write(b[:0x1000])"
${ACME:-$HOME/bin/acme} -l build/bed.txt src/bed.asm
python3 -c "b=open('build/bed.bin','rb').read(); open('build/bed2.bin','wb').write(b[0x1900:]); open('build/bed.bin','wb').write(b[:0x1000])"
${ACME:-$HOME/bin/acme} -l build/liv.txt src/living.asm
${ACME:-$HOME/bin/acme} -l build/off.txt src/office.asm
${ACME:-$HOME/bin/acme} -l build/aqua.txt src/aqua.asm
python3 -c "b=open('build/aqua.bin','rb').read(); open('build/aqua2.bin','wb').write(b[0x1900:]); open('build/aqua.bin','wb').write(b[:0x1000])"
${ACME:-$HOME/bin/acme} -l build/rob.txt src/robot.asm
${ACME:-$HOME/bin/acme} -l build/srv.txt src/server.asm
${ACME:-$HOME/bin/acme} -l build/birch.txt src/birch.asm
${ACME:-$HOME/bin/acme} -l build/frid.txt src/fridge.asm
${ACME:-$HOME/bin/acme} -l build/food.txt src/food.asm
${ACME:-$HOME/bin/acme} -l build/king.txt src/king.asm
grep -wE 'sfx|nlo|nhi|z_[a-z0-9]+' build/labels.txt > build/dashmain.inc
${ACME:-$HOME/bin/acme} src/dash.asm
${ACME:-$HOME/bin/acme} src/paws.asm
${ACME:-$HOME/bin/acme} src/doom.asm
(cd tools && python3 pack.py yard)
grep -wE 'unpack|u_src|u_dst|u_cp|SCREEN|DIGIT0|bfound|nlo|nhi|sfx|fl_load|fl_name|h_on|h_mode|tpic|tshow' build/labels.txt > build/mainlab.inc
${ACME:-$HOME/bin/acme} title/ending.asm
${ACME:-$HOME/bin/acme} -DOVER=1 -l build/over.txt title/ending.asm
${ACME:-$HOME/bin/acme} title/hiscore.asm
python3 -c "t=open('build/ti.bin','rb').read(); assert len(t)<=0x2e00; open('build/ti.bin','wb').write(t.ljust(0x2e00,b'\0')+open('build/hiscore.bin','rb').read())"
python3 tools/mkd64.py amigo.d64 "amigo" "amigo=build/amigo.prg" ti=build/ti.bin@8000 sp=build/sp.bin@9000 g1=build/g1.bin@7e00 g2=build/g2.bin@7e00 g3=build/g3.bin@7e00 g4=build/g4.bin@7e00 g5=build/g5.bin@7e00 g6=build/g6.bin@7e00 g7=build/g7.bin@7e00 g8=build/g8.bin@7e00 g9=build/g9.bin@7e00 ga=build/ga.bin@7e00 gb=build/gb.bin@7e00 gc=build/gc.bin@7e00 gd=build/gd.bin@7e00 ge=build/ge.bin@7e00 gf=build/gf.bin@7e00 gg=build/gg.bin@7e00 gh=build/gh.bin@7e00 en=build/endcode.bin@8000 go=build/overcode.bin@8000 hi=build/hi.bin@0340
