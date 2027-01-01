# AMIGO'S REVENGE - design concept v0.1 (Ulf, TG 20500-20502, 2026-12-26)
"Small dog. Big attitude. No mercy." Manvarg Games. Classic platform adventure with puzzles, humour and secrets,
based on Amigo (French bulldog) and a caricature of Ulf's house. Concept picture: concept-sheet-v0.1.jpg
(visual direction only, not real VIC-II graphics).

## Amigo
Black sturdy body, clear white chest patch, big upright ears, short wide grey-flecked nose, short legs, almost no tail.
First sprite sketch: 12x21 logical pixels, multicolor (3 colours + transparent). Must be BLACKER than in the concept picture.
Animations: run, idle, jump, swim, bark, scratch, yawn, sleep (snores loudly), fart. Idle too long -> scratch, yawn, sleep.

## Worlds, 5 levels each, boss on every fifth
| World | Levels | Boss |
|---|---|---|
| 1 The Kitchen | 1 The Kitchen, 2 Under the Cupboards, 3 The Pantry, 4 The Refrigerator | 5 The Sink Guardian (The Fat Mouse) |
| 2 The Living Room | 6 The Living Room, 7 Sofa Kingdom, 8 The Bedroom, 9 The Laundry Room | 10 Killer Vacuum (The Evil Vacuum Cleaner) |
| 3 The Basement | 11 The Basement, 12 The Boiler Room, 13 The Server Room, 14 Behind the Walls | 15 The Mutant Spider |
| 4 The Garage | 16 The Garage, 17 The Carport, 18 The Tool Shed, 19 The Workshop | 20 The Grease Rat |
| 5 The Garden | 21 The Garden, 22 The Hot Tub, 23 The Apple Orchard, 24 Snowstorm | 25 The Angry Cat |
| 6 The Rat Kingdom | 26 The Underground, 27 The Sewer, 28 The Rat Factory, 29 The Royal Guard | 30 The Rat King |
Plus 12 secret bonus levels, not shown in the ordinary level list.

## Mechanics
Meatballs = extra life. Chase mice and rats. Jump between platforms. Bark paralyses enemies. Bones unlock special abilities.
Hidden bonus rooms. Password after each world. High score list. Own SID music per world.
- Sink Guardian: hit the tap, fill the sink, beat the invulnerable rat, drain the water.
- Server Room: blinking racks; switch off the right equipment to open a passage behind the rack.
- Garage: white Tesla Model 3 (no charger) and black Mercedes W177; the cars are platforms.
- Carport: blue-green 1925 Model T, woodpile, wood panelling, apple crates. Hidden bonus level "Crank It Like You Stole It".
- Hot Tub: bubbling, SQUARE like the real one; jump in to find the secret underwater world (Below the Bubbles).
- Snowstorm: snowdrifts, icy platforms, Husqvarna ST 430T.

## Secrets and score
30 levels, 12 secret, 40 golden bones, 100% completion. Score counts unique finds; no endless points from the same mouse.
At the end show how many points/items/bonus levels remain, not where. Victory over the Rat King: Swedish national anthem
in own SID arrangement from a historical public domain score.

## Technical target
C64 PAL standard machine, 6502/6510 assembler, multicolor character mode (160x200 logical), reusable 8x8 chars + hardware sprites,
SID 6581 and 8580, joystick port 2, PRG and D64, English, freeware with voluntary donations.
Fixed screens; large background objects (cars, tub, Model T) built from characters, sprites kept for Amigo and enemies.

## Plan
Ulf's proposal (TG 20502): start with three working test levels: kitchen, carport, underwater.
STATUS 2026-12-26: concept saved. Ulf's sprite sketch (design/amigo-sprite-sketch.jpg) transcribed exactly by design/extract.py
and shown in VICE on black/purple/blue/light grey (spritetest/, picture design/sprite-test-v0.png). Findings: works on purple and blue
without outline; vanishes on black -> grey hires outline sprite there (costs one extra sprite); light grey patches melt into a light grey
wall (carport) -> use another wall colour. No game code yet. Test levels also as D64, not PRG (Ulf TG 20505-20506).
Waiting for photos of Amigo (promised, TG 20507).

STATUS 2026-12-26, evening: kitchen v0.1 playable (amigo.d64, NAS Developement/C64/amigo). ./build.sh builds, tools/vice.sh tools/play.py <dir>
plays the whole level in VICE on c64lab. Working: run, jump (50 px), one-way platforms, drop through with down, bark stuns mice,
catch, meatball, bones, score, hearts, sleep + snore, sound effects. Missing: music, exit to next level, scratch/yawn/fart, title.
Technique: Amigo = hires black sprite on top of a multicolor sprite (white/pink/grey); outline for dark levels fits in the lower sprite,
no extra sprite needed. Level file 5 KB uncompressed -> must be packed for 42 levels on one disk side.
Photos in ref/ (not in git): Amigo, Tesla, Mercedes W177, Model T, Husqvarna ST 430T.
OPEN: name (Ulf asked: "Amigo Rat Chase?" TG 20520-20521), own GitHub repo (public or private, wait for the name).

MUSIC 2026-12-26: "Doggy Dash" (manvarg, made with Suno) arranged for SID: tools/music.py (score) + src/music.asm (player). 32 bars, loops
after 51 s; voice 1 lead, 2 bass, 3 drums + arpeggio, sound effects borrow voice 3. Compared with the MP3 step by step (pitch content):
0.80 match, 0.15 for shuffled notes. tools/listen.sh records the game's sound. Analysis tools: ~/work/audio (demucs, basic-pitch).

REQUESTED, NOT BUILT:
- Fart cloud: BUILT in v0.4 (fire + down, 1 s, 300 points per mouse, ready again after 2 s).
- GitHub: private repo while developing, public when finished (Ulf TG 20527-20528). Name not decided.
MUSIC FIX (v0.3, TG 20533 "otakt"): cause 1 = the SID envelope delay bug, notes started up to 33 ms late. Cure in src/music.asm: gate off and
envelope 0 two frames before each note, then gate on BEFORE writing attack/decay/sustain. Player moved to the raster interrupt.
tools/solo.py records one voice at a time for timing checks. Cause 2 = a few lead notes placed wrong, corrected against the MP3.
v0.4 (TG 20529, 20541, 20543): fart cloud; "snoring" in the MP3 was Amigo asleep (11 s in), now softer and half as often; build flag NOSNORE for recordings.
Voice 3 (drums + chords) was silent up to v0.3: the SID envelope never rises during sustain, the gate must be cut before each drum. Fixed,
but Ulf approved the music WITHOUT it, so it is off by default. ACMEFLAGS=-DDRUMS=1 ./build.sh turns it on. DECIDED (TG 20551): B, with drums and chords; now always on, the flag is gone.

v0.5 (2026-12-26): level 2 = carport, level files loaded with the Crank It fast loader (src/fastload.asm), fire after a finished level loads the next.
Levels: tools/level.py (shared format) + one file per level (kitchen.py, carport.py). tools/play2.py plays the carport in VICE.

MECHANICS IN ULF'S OWN WORDS (TG 20553), NOT BUILT:
- Snow level outdoors: full of snow; walk to the snowblower and start it, it blows a path once so that you get further.
- Kitchen sink: you can go down through it, but a big rat sits at the bottom and blocks. Tap the water on -> it drowns; let the water out again -> you can pass.
- He loves the kitchen level; build on with the other levels in the same style.
PHOTOS WE HAVE: Amigo (5), Tesla, Mercedes, Model T, snowblower. MISSING: hot tub (square), house/garden, living room, kitchen, basement/server rack, garage/carport.

v0.6 (2026-12-26): levels 3 and 4 = the garage, one door each (Ulf TG 20558-20559): Tesla behind the left door, Mercedes behind the right (the cars in the garage photo are not there any more). tools/garage.py.
Level file now also holds the wall behind each bone/meatball (+54 chars, +72 colours). Tests: tools/play3.py (levels 3+4), tools/teaser.py (pictures).
NEW PHOTOS (ref/, not in git): garage.jpg, new1-3 = square hot tub (black marbled rim, grey panels, green light in the water, black lid; yellow brick wall, glass veranda), new4 = the back of the house in snow at night, new5 = server corner: white wall cabinet with glass door, round white access point, black tower PC, pine panel.
NEXT: hot tub/underwater level, kitchen sink with the rat, snow level with the snowblower, server corner.

v0.7 (2026-12-26): level 5 = the hot tub (tools/hottub.py), swimming like Super Mario Bros (Ulf TG 20571): fire = the legs spin and lift him, otherwise he sinks;
no barking on water levels; surstromming fish can only be farted away (fire + down), the cloud rises, dead fish float up; a push at the surface = a leap.
Level file: +90 split line, +91 water, +92 moving chars, +93 enemy frame, +94 enemy colour. Test: tools/play5.py.

THE SPA WORLD, ULF'S WISHES (TG 20573, 20575, 20576), NOT BUILT:
- A running crab, mini boss at a jet where it bubbles, takes 4 farts (my addition: faster after every hit).
- On spa level 2 you swim into one of the jets and through the pipes for a couple of levels, come out on the other side and leave the tub. Details up to me.
- The whole game should take 10-15 minutes for a fairly good player.
PLAN: hot tub -> below the bubbles (way out = a jet) -> pipes 1 -> pipes 2 -> the crab at the last jet -> out of the tub.
Needs: an exit that opens when everything is found, walls that stop Amigo when he swims (attribute 3), an enemy with 4 lives.

NAME (Ulf TG 20585): AMIGO'S QUEST.
v0.8 (2026-12-26): levels 6-9 (tools/pipes.py): below the bubbles, two levels of pipes, the crab (4 farts, faster after every hit). Gratings open when everything is found.
Walls = attribute 3 (only checked while swimming). Enemies have own frame, colour, hits, speed, bob. Bone counter has two digits. Test: tools/play6.py.
WANTED: splash screen after ref/splash.jpg with Amigo MUCH bigger (TG 20586, 20589), "PRESS FIRE ON JOYSTICK TO START", "CREATED BY MANVARG", own tune = Bark Bit Blues (TG 20588).
Loading picture = Amigo's face (ref/amigo-face.jpg) with "LOADING THE GARAGE"; pack the levels and load a whole world at once (TG 20581).

## v0.9 (2026-12-26): title, loading picture, packed levels
- Name: AMIGO'S QUEST. Title picture `tools/splash.py` (multicolor bitmap), tune "Bark Bit Blues" by Manvarg as SID (`src/blues.asm`, data `src/blues.inc`), fire starts.
- Loading picture `tools/face.py` + `src/screens.asm`: Amigo's face, "LOADING THE ...", twelve bones that turn yellow as the sectors come in.
- Levels are packed (`tools/pack.py`) and loaded one place at a time: g1 kitchen, g2 carport and garages, g3 hot tub and pipes, at $6900. New levels: add to GROUPS and the text list in pack.py.
- To do: way out of the tub after the crab, kitchen sink with the rat, snow with the snowblower, server corner, the rest of the 30 levels.

## v0.10 (2026-12-26): level 2 = the kitchen sink
- `tools/sink.py` (picture), `src/sink.asm` (water), level parameter `lv_kind` = 1. The later levels moved up one: 3 carport, 4-5 garages, 6-10 hot tub, pipes and crab.
- The surface is the raster split line, so the water rises and falls a line at a time. Thing kinds: 2 = tap, 3 = plug (sits tight until the sink is full). hp 0 = cannot be hurt.
- The big rat is two foes side by side (frames RATA/RATB). Sprites now end at $6f00, packed levels load at $7000.
- Test: `tools/vice.sh tools/play7.py build/t7`. Next: the snow level with the snowblower.

## v0.11 (2026-12-26): level 11 = the garden in snow
- `tools/snow.py` (picture), `src/snow.asm` (snowfall, snowblower, tunnel), level parameter `lv_kind` = 2. The drift is too high to climb; touch the handles of the snowblower and it digs a tunnel through it, once.
- Two mice come out when the tunnel is open. The cellar door in the shed opens when everything is found; it will lead to the server corner in the basement.
- The title tune is now an overlay in `ti` ($9400), so the program ends at $2d4e. Sprites end at $7100, packed levels load at $7200.
- Tests: `tools/vice.sh tools/play8.py build/t8` (the level), `play9.py` (the snow is back after game over). Next: the server corner.

## v0.12 (2026-12-26): the uninvited (Ulf: a little too easy)
- `src/guests.asm`: guests cannot be killed, only stunned by a fart; stars circle the head (sprite 7), 50 points the first three times. Mice that have been barked at see stars too.
- Kitchen: a wasp comes in through the window after a while, drifts to the height where Amigo is, never down to the floor. Level 5: a lever on the wall opens the garage door; a fox runs in, but there is also a meatball in the snow (1000 points and a heart). No lever, no fox. Pipes: two bacteria in each level.
- The fox carries a diamond (sprite 7). The first fart makes it drop and bounce away; 5000 points for the one who takes it. More gems in the levels to come (Ulf).
- The crab takes 8 farts. After four it is angry, orange with sparks (sprite 7, double size), and swims after Amigo, round the rocks, a little faster for every hit.
- More animals than sprites: `lv_mux` is a raster line where sprites 2-5 become two other animals; `lv_slot` says who is above and who is below. A guest and an animal that share sprites must stay in their own half.
- The door: attribute bit 7 = cell that shows only door, `opens` in tools/garage.py makes what is outside. A new game unpacks the room again.
- Sprites end at $7cff (limit $7fff), packed levels load at $7d00.
- Tests: play10 wasp, play11 fox, play12 bacteria, play13 crab; `tools/all.sh` runs everything, two at a time.
- WANTED (Ulf): an ending when all 30 levels are done. 5 lives instead of 3 if that many levels need it (LIVES in main.asm).

## v0.13
- 3 lives with 3 hearts each, shown as AMIGOx3. A lost life starts the level again with the points and bones it began with; no lives left = GAME OVER, then the title again.
- Two red fish in the second pipe level swim slowly after Amigo and find their way round the rocks. One fart kills them, 300 points, not needed to get on.
- The program has two parts: $0801-$35ab (limit $3700) and $4c00-$4f67 (limit $5000, snow and sink code, loaded with the sprites; tools/split.py).

## v0.14
- Kitchen: the wasp comes after 3 seconds. A cat (second guest, kind 5) runs across the floor after 9 seconds and then every 30 seconds, from left and right in turn, and meows when it comes. Jump over it, a fart does not help; it hits with its paw, one heart.
- The cupboard to the left opens when Amigo jumps into it from the shelf; jump again for the pink diamond, 500 points. Optional.
- No sprites left for a second wasp or a third mouse: sprites 2-5 are used twice, above and below line 200.

## The last level (30), planned: the conservatory (Ulf TG 20655 and 20657, picture ref/conservatory.jpg)
- Always the last level, whatever the number: home at last, after the Rat King. Until the others are done it is played as level 12. Glass walls with the garden and the covered hot tub outside, wooden floor, long wooden table, black garden chairs, sofa and sideboard, plant, standard lamp.
- Platforms: chairs -> table -> sideboard, sofa. The cast iron stove is lit: its top burns, jump over it.
- A spider goes up and down on its thread from the ceiling lamp. Mice on the floor and on the table.
- Exit: Amigo's own bed in the corner, where he curls up when all bones are found. That leads straight into the ending Ulf wants.
- v0.15: built and playable as level 12 (tools/conserv.py, src/home.asm, lv_kind 3, group g5). The fire is four pictures of 2 x 3 chars (lv_ring), changed every 8 frames. The stove costs a heart and throws Amigo up. Spider = guest kind 6.
  When everything is found, stars show the way to the bed; there he falls asleep, fire goes on and the ending comes.
- Sprites end at $7dff, packed levels load at $7e00. Program ends at $362c (limit $3700), extra part at $4ffd (limit $5000): nearly full, new code needs room made first.

## The ending (Ulf TG 20659 and 20660)
- Ulf makes a picture: Amigo asleep in front of the stove. Shown when the last level is done, with its own tune.
- Shows the points. A high score: write your name, the letters glitter.
- Discreetly at the bottom: PRESS FIRE TO START AGAIN.
- Picture: ref/ending.png (from Ulf) -> tools/ending.py, 40 x 22 cells, own palette for every part of the room, bricks and Amigo's face by hand; three text rows below.
- v0.16: in the game. File "en" on the disk, loaded at $8000 after the last level (title/ending.asm): packed picture, eight pictures of the fire with its light on the floor, the tune, the points and the best score.
  A better score: name of 8 letters by joystick (up/down letter, left/right place, fire when done) or keyboard (return when done). Best score and name are kept at $0340 until the computer is switched off, not on the disk.
- ref/ending.png is not in git; tools/ending.py turns it into title/end_pic.bin, end_fire.bin and end_glow.json, which are.
- Tune: Pixel Breeze by manvarg, a waltz (src/breeze.asm, tools/breeze). Every pulse follows the recording, short notes swing, slower from 66 s on. tools/breeze/check.py compares: 93-100 % of the notes begin within 40 ms.

## v0.16
- Hot tub (level 6): two red fish, one in the deep and one near the surface. The raster line where the sprites change (lv_mux) may now be below the line where the colours change (lv_split).
- Tests: play21 and 22 fish in the hot tub, play23-25 the ending.

## v0.16.1
- Start again after the ending loaded the file of the last group, so level 1 was the conservatory. Fixed in `restart`; play23 now goes through the last level first and checks that level 1 is the kitchen.

## v0.17 (released 2026-12-27): the backyard by night (Ulf TG 20715-20732), levels 12-14, the conservatory is now level 15
- 12 The deer: walks between the grill and the apple tree, eats and turns; its back (line 163) is the only way up to the birch. A fart makes it bolt. The grill burns, a sausage hangs over it. The fox runs past every few seconds.
- 13 The apple tree: five bones and eight apples, all wanted. Thin branches creak, break after 0.8 s and grow again. Two hooded crows: a cry, a moment, then they dive at the place where Amigo was. A bark frightens them away, a fart makes them dizzy.
- 14 The roof, after ref/house-back.jpg: one crow guards the chimney, two bats flutter about and come to Amigo's height. Jump into the chimney: bonus room, eight seconds, red diamonds 200, blue 500, nothing dangerous. Then the smoke takes him up and the chimney smokes for good; no second time in the same life.
- The big stars twinkle (three chars, st_c). Own slow tune: tools/night.py, src/night.asm; title/tune3.asm plays it alone.
- Code: src/yard.asm at $b000 (limit $c000), packed in the level group (g5) with the sprites of the deer, crows and bats. They take the place of the crab and the big rat ($6400-$6cff), which are kept at $c000 meanwhile. Main program calls it when lv_kind >= 4: load, leave, init, frame, draw, music init, music. This is the way to add the coming levels.
- The packed face of the loading picture is now in the RAM under $d000 and comes with the title: main program ends at $3041 (limit $3700).
- Pictures: tools/yard.py, sprites tools/yardspr.py. Tests: play26 deer, 27 tree, 28 roof, 29 chimney, 30 sounds and game over in the backyard. Films: tools/record.py on the emulator machine, tools/clip.py.
- New sounds (Ulf TG 20741-20747): the bark is a "blorp", a proper fart, bubbles when he farts under water, a rush of water for each stroke. Drawn frame by frame in tools/sfx.py -> build/sfx.inc, player in src/sfx.asm (effects 1, 13, 14, 15). Listen: title/sfx.asm and `tools/breeze/listen.sh out.wav sfx`.

## v0.18 (2026-12-27): the basement (Ulf TG 20766-20779), levels 15 and 16, the conservatory is now level 17
Pictures: tools/cellar.py after Ulf's photos, sprites tools/cellspr.py, program src/cellar.asm (group 6, in two parts: $b000 and $c900; what it shares with the backyard is in src/ylib.asm), tune of the sauna tools/hot.py.
- 15 the laundry room. The house spider under the pipe follows Amigo, shivers and comes down on its thread; a bark sends it up, a fart makes it fall and curl up. The one on the floor stands still and then dashes (jump over it; a bark drives it off). Mice from the hole every eight seconds, two at most, points for the first six. The laundry basket is pushed off the tower and in front of the hole: 500 points, and the room is not done without it. The washing machine: green lamp = open, rattles, spins (red lamp) and shakes off whoever is on it.
- The bonus room, in the drum: jump at the round window while the lamp is green. Eight seconds, fourteen diamonds, ten of them go round; three lifters turn with the drum and can be ridden. Then he is whirled round and thrown out. Once only. (Socks became diamonds: they are easier to see.)
- 16 the sauna. The hand of the dial is the heat: full = one heart. Seconds to full: floor about 45, middle bench 17, top bench 11. Fart: hotter, but the foot goes away for a while. The bucket (as many dips as he likes, one each jump) sets the heat to nought and makes him wet for ten seconds; jump on the stove or bark beside it while wet = steam that lifts him to the two shelves, the only way up there. The slats glow and burn if he stands still for a second and a half. The foot kicks but does not hurt. The tune goes twice as fast when it is hot.
- Not built: Amigo in the mirror, the rats that gnaw the hole open again (belongs to the rat kingdom).
- Tests: play31 (laundry room), play32 (drum, the way through the room, a lost life), play33 (sauna), play34 (game over in the basement).

## v0.19 (2026-12-27): the bedroom (Ulf TG 20790-20798), level 17, the conservatory is now level 18
"Do not wake them!" Pictures tools/bed.py after Ulf's photos, sprites tools/bedspr.py, program src/bed.asm (group 7, in two parts: $b000 and $c900), tune tools/lull.py + src/lull.asm (Brahms' lullaby as a music box, 50 notes checked against a recording).
- The bed is seen from its foot (Ulf TG 20798): two pillows with a tuft of hair each, the duvet with two hills, four feet. No faces.
- The noise meter: bark 110, hard landing on the floor 60, on wood 28, loose board 44, sneeze of the dust bunny 90, moth 14; one less every second frame. The duvet and the rug are silent. When it is high the music box stops and a yellow sign comes up. Full = the light goes on, a big hand carries Amigo to the start, one heart.
- Somebody turns over now and then: a wave goes through the duvet. Jump on it and he flies up, into the painting or to the cupboards; stand still and it throws him on the floor. A fart starts the wave.
- Eight wardrobe doors open and close by themselves and are the stairs. Bones in three of them. Shut in = noise until it opens again.
- Moths push him; a bark (loud) or a fart (quiet) makes them dizzy. The clock starts at 06:00, one minute is three seconds; 07:00 rings: one heart, then snooze from 06:40.
- The bonus room, in the painting: the river, eight seconds, two boats to ride, branches and lily pads, diamonds. In the water = out again, no heart lost. Once only.
- The picture has exactly 256 characters: anything new in it must replace something.
- Tests: play35 (the room), play36 (light, clock, a lost life, moth, bunny, river, on to the last level); tools/record.py bedall plays the room through with the stick alone.

## v0.20 (2026-12-27): the living room and the moon (Ulf TG 20810-20819), level 18, the conservatory is now level 19
Pictures tools/living.py after Ulf's photo (no christmas), sprites tools/livspr.py, program src/living.asm (group 8), waltz tools/waltz.py + src/waltz.asm.
- Six rats come out of the fireplace, two at a time, and all of them must go (11 things: 4 bones, a sausage, 6 rats). Jump on them. A bark turns them round, a fart makes them dizzy, and a dizzy rat is caught from any side. When the last one is out they run faster. They leap about every third second: twice as often was too hard for the test player.
- On his way up over a rat nothing happens; on the ground or level with it he is bitten.
- The sofa is a trampoline: hold up and he goes higher every time. A rat on the seat is flung away when he lands.
- The painted tree: three branches, four flowers that open and close; only an open flower carries him.
- The television changes between snow, a fish and the moon; the remote control on the table changes it too. Jump into it when the moon is on.
- The fire spits embers onto the floor: one heart, they lie there for a while.
- The moon, the LAST bonus room, once only: 16 bars of An der schoenen blauen Donau (Strauss 1867) = 15 seconds, low gravity, 14 diamonds, a fart in the air is a rocket. He is dark grey there with a glass helmet, black does not show in space. 39 of 39 notes checked against a recording (tools/pitchw.py).
- Tests: play37 (the room, the moon), play38 (ember, a lost life, time up, game over, on to the last level); tools/record.py livall plays all of it with the stick alone: 11 of 11, 14 of 14 diamonds, 62 s, one heart lost.

## v0.21: after Ulf's first play through to the sauna
- He never saw GAME OVER: it was only in the score line, and fire (he barks all the time) started the kitchen after a second and a half. Now the picture goes dark, GAME OVER in big letters (eight sprites, `big` in main.asm) for at least three seconds, then BACK TO THE START and the title. A lost life: 2 LIVES in the same letters.
- The bucket: he bounced straight up and fell in again, so the three dips went in one go. Now no limit, but he has to stand on something between two dips. Water splashes out of it all the time, a lot when he jumps in.
- A sign tells how to get to the shelves: WET DOG = STEAM. A wet dog on the stove makes steam without barking and is not burnt.
- The foot got a big toe and a heel, it looked like an arm.
- CANDY on the title: INFINITE LIVES ACTIVATED, YOU COWARD. The score line says COWARD instead of AMIGOx3 (`cheat`), until the computer is turned off.
- Tests: play39 (lives, game over with hammering on fire, title, CANDY typed with xdotool). tools/vicemon.py looks at the number of lives during every test: never more than three.

## v0.22 (2026-12-27): the office and the shrimp tank (Ulf TG 20843-20851), levels 19-22, the conservatory is now level 23
Groups: 9 = level 19 (file ga, conservatory after it), 10 = levels 20-22 with code in two parts like the bedroom.
### 19 the office - tools/office.py, offspr.py, src/office.asm
- The desk chair rolls, a fart on it is the engine, it bounces at the walls. The printer prints a sheet: hop on it when it has become a paper plane and ride. Two computer mice (jump on them, a bark turns them), hot coffee, sparks along the cable.
- Walk on the keyboard: every step types a letter of a mail to Ulf. All of it = 500 points and a heart, and it counts as a thing. A nap in his own bed heals one heart, once.
- When all 8 are done the lid of the tank opens: that is the way out.
### 20 the tank - tools/aqua.py, aquaspr.py, src/aqua.asm (for 20-22)
- AIR: 8 bubbles, about 26 seconds. New air in the columns of bubbles and at the surface. Out of air = a heart at a time.
- Three flatworms, never more than two whole ones at once. Down + fire (the bubble cloud) splits one in two small fast ones, the cloud kills those. The glass cleaner on its round pushes Amigo and squashes worms.
- Four shrimps, kind. They dash away backwards, a worm eats one that has just dashed. 500 points for each that is left when the cave opens.
### 21 the cave
- Dark: the picture is kept in the RAM under the KERNAL ($e000) and shown cell by cell where he swims. Five jellyfish are lamps: touch one and a circle is lit, and it counts as a thing.
- Four hydras: shut, tremble, reach out and burn; the cloud shuts them. Two cyclopes swim in jerks.
### 22 the lair, boss: the dragonfly nymph
- Keeps its distance and his height, shakes, shoots its jaw like a harpoon. Bites it into the rock it is stuck for three seconds: the cloud, or swim into it. Three hits, 500 each and 2000.
### Music
- Our own (tools/aquatune.py, src/aquatune.asm): slow notes over rippling chords behind a filter that opens and shuts like waves, F major with a raised fourth; the cave and the lair have a slower one in D minor.
### Tests
- play40 (office), 41 (tank), 42 (cave), 43 (lair, on to the last level); tools/record.py aquatank, aquacave, aqualair play each level through with the stick alone (25, 28 and 24 s).

## v0.23 (2026-12-28): the living room at night, the robot vacuum cleaner (Ulf TG 20884), level 23, the conservatory is now level 24
Group 11 (file gb, conservatory gc), lv_kind 19: tools/robot.py, robspr.py, src/robot.asm.
- The robot has eaten three bones (they are shown on the television, with its face: asleep, happy, angry, choking; now and then a hint: a sock falls on a robot).
- It cleans to and fro. Amigo on the floor in front of it: red eyes, half a second, then it charges faster than he runs, until it hits the wall. The fewer bones left in it, the faster.
- Four socks on the furniture: touch one and it falls. The robot chokes on it for four seconds, stars; jump on it and a bone comes out. A bone left on the floor is eaten again. A sock comes back after a while, so it can always be done.
- Stand on it and ride; after two seconds it throws him up to the ceiling. A bark turns it round, the fart cloud chases it away. Empty: it goes home to its dock and sleeps.
- Dust rats drift down from the ceiling, sit, leap on. Jump on them, bark them away, or the cloud.
- The sofa is still a trampoline. The flowers are shut, the way up is the table and the branches.
- main.asm brakes everybody who does not hold up: `flung` in robot.asm adds the rest when the robot throws him.
- Tests: play44 (everything), play45 (lost life, game over); tools/record.py robotall plays it with the stick alone: 30 s, one heart lost.

## v0.24 (2026-12-28): all 29 levels, the conservatory is level 29 and the last one
Groups 12-16 (files gc-gg, conservatory gh). Shared by them: tools/newlev.py (blocks of cells, sprites), src/vlib.asm (falling, blocks, meets: jump on it, bark, cloud, bite), src/tracks.asm + tools/tracks.py (old tunes for three voices). tools/tlib.py = the start of their tests (#lib).
- 24 the server corner (ref/server-rack.jpg, TG 20886), lv_kind 20: fans that lift and blow, displays, plugs, the power switch. src/server.asm.
- 25 the giant birch (ref/birch.jpg, TG 20888, 20894: like Aztec Challenge but easier), lv_kind 21: 20 metres of trunk that rolls down (25 was too long, TG 20921), twigs (they shake first), hanging twigs, stubs, magpies (bark), wind; a lost life begins half way or at the top. Then the crown with the nest. Tune: Grieg, Morgenstemning. src/birch.asm.
- 26 the refrigerator (invented, TG 20905), lv_kind 22: icy shelves, eggs that roll down from shelf to shelf, the lamp goes out and the mould wakes up (his head against the lamp lights it), a tin of herring that swells and bursts and throws him up. src/fridge.asm.
- 27 the food cellar (ref/food-cellar.jpg, TG 20892), lv_kind 23: stand on a bottle with a violet label: it shakes, the foam lifts him; the bottle that lies down shoots its cork, the champagne shoots one that bounces; a ghost lives in the bottle with the blue label: comes behind his back, shy when he looks, a bark sends it home, the cloud ends it. Tune: Bellman, Gubben Noak. No brand names. src/food.asm.
- 28 the Rat King, lv_kind 24: walks after him, throws cheese to where he stands, jumps so that the floor shakes. The cloud makes him dizzy (picture on the wall), jump on his head = the crown. He has two more on the wall, gets angrier, the music faster (Grieg, I Dovregubbens hall). Without a crown he is a small rat. Amigo wears the crown, the tune of Du gamla, Du fria. src/king.asm.
- SPACE at the title: how to play (TG 20903), tools/help.py; loaded with the title at $a700, src/screens.asm tpic.
- The score line says LEVEL 25 instead of L=25: Ulf had read it as lives (TG 20910).
- Group 16 and up: the letter in the file name is $30 + group (an ORA was wrong there).
- Tests: play46 server, 47 birch, 48 refrigerator, 49 food cellar, 50 king, 51 how to play, 52 the count of bonus levels. Films: tools/record.py serverall, birchall, fridgeall, foodall, kingall, each with the stick alone (19, 38, 23, 15, 30 s).
- Everything on ONE disk (Ulf TG 20808): 38 blocks free.
- Five lives (TG 20925): everybody should be able to play it through. The ending tells how many of the 4 bonus levels he has found (bfound in src/main.asm, set when lv_kind is 7, 10, 12 or 14; emptied by newgame), test play52.
- Ulf wants to release it at 00:01 on 2027-01-01 (TG 20926).

## v0.25 (2026-12-31): after Ulf's play through of all levels (TG 21303-21314)
- Level 10: the fish swims between the grating and the rock. tools/level.py swim() stops the build when a fish or a bacterium patrols through rock.
- Each bonus room once per game (bfound decides, also after a lost life). Tests play54, play55.
- Food cellar: the ghost peeps out of its bottle, is back after two seconds, and waits in sight when it is the last one. Test play56.
- Bones count past 99 (bone1 in main.asm: the first digit takes the place of the x). room keeps the whole top line, also COWARD.

## v1.0 (2026-12-31, tested as v0.26): game over in the churchyard, a list of the best scores on the disk (TG 21315-21332)
- Game over: the big letters, then "REST IN PIECES" on the loading picture and the file "go": title/ending.asm assembled with OVER=1. Picture and skeleton: tools/skeleton.py. The skeleton is drawn from a list
  of angles, four frames of 12 x 14 cells are stored, four more are mirrored by the program; a step on every quarter note (table dance).
- Tune: Danse macabre, Saint-Saens 1874 (tools/danse.py), own setting for src/tracks.asm; TR_INS adds note 253 = change instrument. Call of the violin, the bones, the violin, bones an octave up, 68 s.
- Both the ending and the game over go to the title (present in main.asm). Both write names into the list.
- The list: five places at $0340, file "hi" (title/hsfile.asm, 1 block). Saved with S0:HI and the KERNAL's SAVE, the drive's answer is read afterwards. On a write protected disk nothing happens and the game goes on.
  It is read the first time the title is shown. H at the title shows it: title/hiscore.asm at $ae00, behind the help page in "ti".
- The disk has 2 blocks left. main ends at $36ca of $3700.
- Tests: play57 (churchyard, name, saved), play58 (H and SPACE at the title), play59 (the same as 57 on a protected disk, RO=1), play60 (started from a disk with a saved name, then the ending). Film: tools/record.py over
  (labels.txt with o_frame out of build/over.txt).

## Later (not now, Ulf TG 20940, 2026-12-28)
- An indie release on cartridge (EasyFlash, 1 MB; the game is about 160 kB): another loader in place of src/fastload.asm, all tests again. With 2-3 Amigo demos on the same cartridge.
- Not tried yet on a real 1541 drive, only in VICE (true drive emulation) and on a C64 Ultimate.

## v1.1 (2027-01-01): more tunes, after the review by Louie from Australia
- He found the usual tune too much for this kind of game and liked the soft one of level 12. Doggy Dash is now only in the snow (11) and with the robot (23).
- New, made for the game, all for src/tracks.asm (now a part of the main program): Amigo's Stroll (tools/stroll.py) 1, 2, 6, 7, 15, 29; Paws in the Dark (tools/paws.py) 3-5, 8, 9, 18, 19, 24, 26;
  The Claws of Fate (tools/doom.py), a dark choir, for the crab (10). src/tunes.asm chooses. Notes of the last two and the player of Doggy Dash (src/dash.asm) are packed with their levels and unpacked to $c900.
- The crab takes 7 farts, angry for the last 3; the fastest round is gone.
- The file sp is packed (4918 bytes, was 12800), loaded at $9000: 18 blocks free, and it loads faster.
- Listening: title/tune4.asm, -DPAWS=1 or -DDOOM=1. Tests play61, play62: every level has its tune. Film: tools/record.py crab.
- Food cellar: when the foam had sunk the neck of the bottle was drawn with `lda #T_li0 / bne`, T_li0 = 0, so it fell through into `piece` with height 0 and wrote two bytes outside the screen. In v1.0 they landed at $f705,
  harmless; in v1.1 in the program. Now a jmp. Found by play49 and play56.
