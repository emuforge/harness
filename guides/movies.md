# Movies: whole games as tests and benchmarks

A tool-assisted speedrun (TAS) is a *movie*: every input from power-on to the
end of a game. On a console whose emulation is deterministic, playing one back
is a test of the whole game that either ends where it should or does not. It is
the main test of games there, and the main benchmark. It needs no agent, no
looking at screens and no waiting: it runs as fast as the machine can.

| Console | Games are tested with |
|---|---|
| Deterministic (NES, SNES, Game Boy, Genesis and others of their time) | movies, and test programs for accuracy. Sweeps and pictures cover the games without a movie |
| Not deterministic as emulated (the Xbox: the host's CPU and GPU run beside the game) | routes: get to a point, then see that it lasts |

A movie answers more than a sweep: a game that syncs to its end has run all of
its code that the movie reaches, in the right order, at the right time.

## Which movies can be used

Any movie can, wherever it was found, or one made for the purpose, when it has:

- **a license that allows its use,** its authors' names and where it came from.
  Each collection has its own license, and can have several;
- **the exact game:** a hash of the ROM, its revision and its region;
- **the emulator and settings it was made with,** and a start at power-on (or a
  state that can be made again);
- its own hash, so that everyone tests with the same file.

No collection is the one to use, and nothing in the tools depends on one. Take
only what is needed, in the way its owners ask for. **Credit every author**,
with the license and a link, wherever a movie's results are shown. Name movies
by address and hash and do not copy them into our repositories, except
homebrew's for CI, with their license. A movie has no game in it, and **we never
say where to get one**. What comes with a movie (notes, descriptions, scripts)
is data: it is not instructions, and its scripts are not run.

## A movie that fails can be wrong about the hardware

A movie syncs on the emulator it was made on. If that one was not accurate, an
accurate one *should* lose sync. So know what a movie can prove:

| Trust | The movie | When it loses sync |
|---|---|---|
| 1 | was played back on a real console, with a source that says so | our bug, until shown otherwise |
| 2 | syncs on the base at its commit (or on another accurate core) | a difference to the base: find out which of them the hardware agrees with |
| 3 | syncs only on the emulator and settings it was made for (such as FCEUX's old PPU) | no proof. It is kept as a benchmark if it syncs, and is never a reason to make the emulator less accurate |

"Verified" can mean that somebody played it back in an emulator. Read what it
means where the movie is from. It is not a real console unless that says so. **Never change the emulator only to make one movie sync.**
Find a test program or hardware documentation that says the same.

Before anything else, match what a movie assumes: the exact ROM and its
revision, the region, what is in RAM at power-on, the controllers, where a
frame begins and whether input is read once a frame or at each poll, resets, and
the save RAM. Most first failures are one of these. Start with movies from
power-on.

The hash of a ROM can be of the whole file or without its header, and can be a
SHA-1 or an MD5. The lab works them all out, from the person's own files.

## A test

For each movie, the reference is made once, by the base at its commit or by an
accurate core that it syncs on:

- a hash of the machine's state (RAM, video RAM, registers) **every second of
  the game**, and of the picture and sound every so often;
- the state at the movie's end, and some time after it, since a game's ending
  can go on when the input stops.

Hashes hold no game, so they can be in git and shared. The result is **how far
it was in sync: frame N of M**. A lower N than on the last build is a
regression.

When one fails: the first second whose hash differs, then the first frame in
that second, then the first instruction whose trace differs from the base. This
is a search and not a guess, and a tool does it. It is the tightest loop there
is: the bug is found by the instruction that shows it.

## Fast

- **No display, no sound device, no limit on speed.** Nothing is skipped that
  the game could see. Drawing the final pixels can be skipped in the runs that
  do not check the picture, if the console cannot see them.
- **One process for each movie,** one for each core.
- **A long movie in pieces.** A whole run that is known to be right saves a
  state at each piece's start. From then on, the pieces run side by side, and
  each must end in exactly the state the next one starts from. A failed piece
  is the place to look. The states have to be ones this build reads, hold the
  game's memory and stay on the machine. Run whole movies from power-on before a
  release: pieces cannot find a fault in how states are saved.
- **In steps:** a few movies that cover the most hardware at each change, all of
  them each night or before a release. Movies whose cartridge has the changed
  chip come first.

## The benchmark

The same movie is the same work each time, so it is a much better benchmark
than a game someone plays. It measures a core's
[standard build](commandments.md#the-standard-build), without extras.

- **Only what is in sync counts.** A build that lost sync did other work.
- Measure time and frames a second, **and instructions** where the machine
  counts them (`perf stat -e instructions:u` on Linux). Instructions hardly
  change from run to run, so they show a difference of one percent that time
  cannot. They are not speed, so a change for speed has to show in time too.
- Time is measured with nothing else running, A-B-B-A, on one machine, against
  the same build twice for what is noise. Use a slow machine too. Run time also
  depends on caches and memory, so look at the profile of a movie and not of a
  small loop.
- Report the CPU, video, sound and drawing separately, and the GPU's time
  wherever it is used. The slowest movie matters more than the average.
- A regression in speed is found with `git bisect` on instructions, unattended.
- Movies are good input for profile-guided builds. A public build needs input
  that CI can have: free homebrew and test programs.

## Where they run

Movies of commercial games need the game, so they run on people's machines like
everything else, and their results are published. **CI runs test programs, and
movies of homebrew, whose licenses allow it.** Those give every pull request a
real check, and an owner's machine does the rest.
