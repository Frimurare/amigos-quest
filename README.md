# Amigo's Quest

A platform game for the Commodore 64 (PAL), written in 6502 assembly. Amigo, a black French bulldog, clears the house of mice, rats and other uninvited guests. 29 levels, four hidden bonus rooms, a list of the best scores that is saved on the disk.

- Joystick in port 2. At the title SPACE tells how to play and H shows the high scores.
- Up jumps, fire barks, down + fire lets one go. Under water fire swims.
- `amigo.d64` is the game: `LOAD "*",8,1` and `RUN`.
- Build: `./build.sh` (Python 3 with Pillow and numpy, ACME). The title and loading pictures are made from photos that are not in this repository.

Game and music by Manvarg.
