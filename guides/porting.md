# How an emulator is ported

Good emulators exist for most consoles, and they are years of research. emuforge
builds on them in the open: it takes one whose license allows that, credits
it, ports it to Rust piece by piece with the original as the test, and then
makes it an emuforge emulator ([spec](spec.md)). A port is a derived work. It
is called one, and it keeps the original's notices.

## 1. Survey

Look at the established emulators, test suites and hardware documentation for
the console. Write down:

- for each candidate: its license (step 2), its language and size, how it is
  built, whether it is maintained, its accuracy as *its own* documentation
  states it, and how separate its core is from its interface;
- **the features players expect**, from all of them, for `docs/features.md`;
- the test programs there are, and the license of each;
- **the movies there are** ([movies](movies.md)), how many name their ROM, and
  the emulators they were made for. When many sync on a candidate, it is a
  stronger base: each is a whole game to test the port with;
- what a person has to supply (a BIOS, or the firmware of a cartridge's chip)
  and whether it can be emulated without.

## 2. The license, before any code

Read the license files **and the headers of the files you want**. GitHub's label
is a guess, and one project can have several licenses. Parts it took from others
have their own.

| License | Can be ported here |
|---|---|
| GPL-3.0, or "version 2 or later" | yes |
| LGPL-2.1 or later, MPL-2.0 (without its "incompatible" notice) | yes |
| MIT, BSD-2/3, ISC, Zlib, Apache-2.0 | yes, with its notices |
| **GPL-2.0 only** | **no**: it does not go together with GPL-3.0 |
| **Non-commercial, "personal use", or no license** | **no**, however well known it is |

"GPL-2.0" on GitHub can be "only" or "or later": the files' headers say which.
Where it is not clear, ask its authors or choose another one. Code that cannot
be ported is not a source to write from either. Running such a program to
compare what it shows is fine, if its license lets you run it.

Examples, to check again before using one, since licenses and parts change:

| Project | What was found | So |
|---|---|---|
| [Mesen2](https://github.com/SourMesen/Mesen2) (NES, SNES and others) | GPL-3.0; archived | a candidate |
| [ares](https://github.com/ares-emulator/ares) (NES, SNES and others) | ISC; its third-party parts have their own | a candidate |
| [bsnes](https://github.com/bsnes-emu/bsnes) (SNES) | GPL-3.0 or later; its parts have their own | a candidate |
| [TetaNES](https://github.com/lukexor/tetanes) (NES) | labelled Apache-2.0; already Rust | talk to its author about working together first |
| Nestopia, FCEUX, puNES (NES) | labelled GPL-2.0 | read the headers: only "or later" will do |
| **[Snes9x](https://github.com/snes9xgit/snes9x) (SNES)** | **non-commercial use only** | **cannot be ported or used as a source** |

## 3. Choose one base

Choose one main base, at one commit. Prefer a clear license, accuracy that tests
show, and a core that stands by itself. A port of two emulators at once has
no reference to test against. Others can be credited sources for single parts.

Fill in `ATTRIBUTION.md` now: the project, its authors, its license, the commit,
and which of its parts are ported. If the project is active, tell its authors
what you plan and offer fixes back. If it is already Rust, joining it can
be better than another emulator.

## 4. Make the original the test

Before porting, build the base at its commit, outside the repository, so that
it can be run beside the port:

- a trace of the CPU (registers and cycles at each instruction);
- a hash of the picture at each frame, and of the sound;
- the result of each test program;
- **for a deterministic console, the hashes of each movie** that syncs on the
  base ([movies](movies.md)). Test programs say that a part is right, and movies
  say that the parts are right together, for a whole game.

A part is done when it agrees with the base, or when hardware tests show that
the base is wrong. Then say which test.

## 5. Port from the inside out

The CPU first, against traces and test programs. Then memory and the cartridge,
video, sound and input, and then the cartridges' special chips, those that the
most games use first. Each step:

- is small, builds, and is tested against the base;
- is Rust as it should be written, not C++ in Rust's syntax: clear ownership,
  no shared mutable globals, types for the hardware's units;
- keeps the base's timing model until the port agrees with it. A faster design
  comes after that, with the accurate one as its test.

As soon as the CPU, video and input work together, play the shortest movie. Each
one that syncs to its end stays in the tests for good. Progress is the number of
those, and of frames in sync.

Agents can work on separate parts at the same time, once what is between them
is written down as types and tests.

## 6. Make it an emuforge emulator

The core's interface is there from the first step that runs
([cores and front ends](frontends.md)), since the tests use it too. Now add the
libretro core and our front end from forge's shells, settings, savestates, what
`docs/features.md` calls common, the lab and the first results. Then launch it.
