# How an emulator is ported

**This is one of two ways.** An emulator can also be
[written from scratch](from-scratch.md), and an owner decides which way it is.

Good emulators exist for most consoles, and they are years of research. emuforge
takes one whose license allows it, credits it, ports it to Rust piece by piece
with the original as the test, and then makes it an emuforge emulator
([spec](spec.md)). A port is a derived work. It is called one, and it keeps the
original's notices.

**A base is source code under a license, and not a partner.** Everything is
decided and built here. No step needs anything from its project but what it has
published, and nobody contacts it
([rules](rules.md#projects-we-port-from)).

## 1. Survey

Look at the established emulators, test suites and hardware documentation for
the console. Write down:

- for each candidate: its license (step 2), its language and size, how it is
  built, whether it is maintained, its accuracy as *its own* documentation
  states it, and how separate its core is from its interface;
- **the hardware that the console's games use** (regions, cartridge chips,
  controllers, other devices) and its file formats, for `docs/features.md`. Other
  features of those emulators are [extras](commandments.md#extras) unless they
  are in the [base](commandments.md#the-base), and are not ported;
- the test programs there are, and the license of each;
- **the movies there are** ([movies](movies.md)), how many name their ROM, and
  the emulators they were made for. When many sync on a candidate, it is a
  stronger base: each is a whole game to test the port with;
- what the console itself runs (a BIOS, a boot ROM, the firmware of a cartridge's
  chip), what games use of it, and the public documentation there is.
  [Replacing it is our work](#what-the-console-itself-runs), so plan it.

## 2. The license, before any code

This table is for an emulator under the GPL. **When the base's license is
permissive** (MIT, BSD, ISC, Zlib, Apache-2.0 or MPL-2.0), an owner can choose
MPL-2.0 for the port instead, as for one written from scratch: the base's files keep
their notices, and its license is named beside ours (gbemu is MPL-2.0 AND MIT, from
SameBoy). Into one under MPL-2.0, [fewer licenses fit](from-scratch.md#license).

Read the license files **and the headers of the files you want**. GitHub's label
is a guess, and one project can have several licenses. Parts it took from others
have their own.

| License | Can be ported here |
|---|---|
| GPL-3.0 or later, or "version 2 or later" | yes |
| GPL-3.0 only, or "GPL-3.0" without "or later" | yes, and then the emulator is GPL-3.0-only. Its `Cargo.toml`, `deny.toml`, `README.md` and `ATTRIBUTION.md` say so, and that code does not go into forge |
| LGPL-2.1 or later, MPL-2.0 (without its "incompatible" notice) | yes |
| MIT, BSD-2/3, ISC, Zlib, Apache-2.0 | yes, with its notices |
| **GPL-2.0 only** | **no**: it does not go together with GPL-3.0 |
| **Non-commercial, "personal use", or no license** | **no**, however well known it is |

"GPL-2.0" on GitHub can be "only" or "or later": the files' headers say which.
Where they do not make it clear, choose another one. Code that cannot
be ported is not a source to write from either. Running such a program to
compare what it shows is fine, if its license lets you run it.

Examples, to check again before using one, since licenses and parts change:

| Project | What was found | So |
|---|---|---|
| [Mesen2](https://github.com/SourMesen/Mesen2) (NES, SNES and others) | GPL-3.0; archived | a candidate |
| [ares](https://github.com/ares-emulator/ares) (NES, SNES and others) | ISC; its third-party parts have their own | a candidate |
| [bsnes](https://github.com/bsnes-emu/bsnes) (SNES) | GPL-3.0 or later; its parts have their own | a candidate |
| [TetaNES](https://github.com/lukexor/tetanes) (NES) | labelled Apache-2.0; already Rust | a candidate. What is already Rust still has to meet the [spec](spec.md) |
| Nestopia, FCEUX, puNES (NES) | labelled GPL-2.0 | read the headers: only "or later" will do |
| **[Snes9x](https://github.com/snes9xgit/snes9x) (SNES)** | **non-commercial use only** | **cannot be ported or used as a source** |

## 3. Choose one base

Choose one main base, at one commit. Prefer a clear license, accuracy that tests
show, and a core that stands by itself. A port of two emulators at once has
no reference to test against. Others can be credited sources for single parts.

Fill in `ATTRIBUTION.md` now: the project, its authors, its license, the commit,
and which of its parts are ported.

The base stays at that commit, so that the test stays the same. A later fix of
its project can be ported like any other code, when its license still allows
it: name its commit in `ATTRIBUTION.md`. What is found wrong in the base is fixed
here, with the test that shows it.

### What the console itself runs

**A game is all that a person has to supply.** xbemu started this: it has no BIOS
and no dashboard, as it does the kernel's work itself. Every emulator does the
same for its console's BIOS, boot ROMs and firmware. Until a replacement is
there, `docs/status.md` says which games wait for it. **[How it is replaced](firmware.md)**
has the rules: what it rests on, how the original is watched at its boundary, and what each
change records. The lessons below are from the replacements so far.

- **A base's license does not cover the console maker's files that it has.** Look
  for them in the base's repository (`.bin`, `.rom`, long tables of bytes), and
  read what text they have. They are not ported, copied, packaged or put in a
  repository, and the port is not tested with them. Only a developer's own dump is
  ever run, to [watch the original](firmware.md#watching-the-original).
- Write the replacement from public documentation, from what games and test
  programs need, and from what the original is seen to do at its boundary. Never from
  its bytes, or from a disassembly of it. ATTRIBUTION.md says what it rests on.
- It does the console's work for every game, and recognises none.
- **Find out what it has to do from outside:** log what the game reads from the hardware and
  writes to it, up to where it waits. Look at how games call it, in many games.
  The maker can have put some of its code into each cartridge too, the same as in
  its ROM. Do not disassemble that either: log what it does.
  Games also read the replacement itself as data, some of them through a pointer that is 0, and wait for its variables. mdemu's
  [`tools/bios.py`](https://github.com/emuforge/mdemu/blob/main/tools/bios.py) logs that and tries values, as an example for other consoles.
- **Games call addresses inside it, and not only its table of entries.** cvemu's log of every
  entry into OS7 found more than 30 such addresses. Compare what each game passes there, and
  what it does next, with the table's routines: most are one of them, and get a jump there.
  Some games read port numbers or lists out of it, and one stopped when new code took the place
  of bytes it never called. Keep every address that no game is known to need as it was before,
  and run many games after moving code ([cvemu's OS7](https://github.com/emuforge/cvemu/blob/main/docs/hw/os7.md)).
- **Arguments can follow the call,** as words that the routine reads and steps over. A stack that
  grows a little at each call of one routine says so. Read the game's own code at the call, and
  not the console's: the cartridge's code is the game.
- **Keep the replacement's own state on the caller's stack or in registers,** and not in the
  console maker's RAM area: games put their stack there too.
- **Once the original can be watched, keep state where it keeps it.** Its variables, the layout of
  what it keeps in the game's RAM (song areas, timer tables, queues) and the markers it leaves
  there: a comparison puts our results into the original's state, so state kept elsewhere looks
  like a difference everywhere. cvemu's song routines went from changing 89 games to 4 once their
  layout was the original's.
- **Count as the original counts.** A game can depend on a quirk: OS7 moves C bytes and B - 1 pages
  for a count of BC with both not 0, and James Bond 007, Q*bert and Popeye stopped while ours moved
  all of BC (Popeye's read ran over its own stack).
- **Keep only the registers that the original keeps, and push little.** Where its registers differ
  after a call in every game watched, the games do not rely on them, and a game's stack in its
  interrupt can come down to bytes that the routine itself uses: Donkey Kong Junior's reached the
  marker after its song areas. Where a game does rely on what comes back, its own code shows what
  (BC's Quest for Tires II loops until the register that only the call moves reaches its end).
- **A screen of the original leaves the machine set up.** Compare the video chip's registers and
  which parts of video memory hold something, at the same moment of a game, with the original
  and with ours (cvemu-dev `regs` and `vram`): OS7's option screen is in another graphics mode than
  ours guessed, and Venture, Mouse Trap and Carnival drew the colours ours left as patterns.
- **What an agent knows of the original from its training is a guess at most,** for an owner to
  allow for that console. A game has to show it before it stays, and the comment says which game.
- **Put your replacement into the base too,** in place of its files, so that both start
  the same way and the port can be compared. **That cannot find what is wrong with the
  replacement,** as both have it: both stop at the same place and agree. Look at
  pictures of every game, and at how many different memories each one had.
- **Run many games after each change to it,** and not only the one that it is for. A
  change for one can stop another. That is not all games each time: make several changes
  at once, and run the games that they can affect and a new random sample, across regions. The
  ones that got worse stay in the set. All games are for the end.
- **Let one build run many versions of it.** A private copy that reads the replacement from a
  file can run several ideas on the same games side by side, and planted faults
  too: 91 of them took 32 seconds that way, and over 4 minutes one after another.
- **An experiment changes one thing.** When it has three parts, run each by itself: one
  can be right and another can break games. Add a part only when it changes something.
- **Its variables go where games cannot lock or use memory.** See what games protect and
  write before choosing a place.
- **Compare the regional versions of a game before a reply depends on the region.** Most of
  the time they stop in the same way. A script's press at another moment can also
  look like a difference. A disc or a cartridge says its region itself.

## 4. Make the original the test

Before porting, build the base at its commit, outside the repository, so that
it can be run beside the port:

- a trace of the CPU (registers and cycles at each instruction);
- a hash of the picture at each frame, and of the sound;
- the result of each test program;
- **for a deterministic console, the hashes of each movie** that syncs on the
  base ([movies](movies.md)). Test programs say that a part is right, and movies
  say that the parts are right together, for a whole game.

`forge-bench` compares the memory after each frame, the pictures, the sound and
the speed, on all of a person's games
([compare-with-base](playbooks/compare-with-base.md)). Use it from the first
games that run, and after each new board, chip or sound channel.

A part is done when it agrees with the base, or when there is proof that the
hardware does something else. Then say what the proof is.

**The base is where a port starts, and not the last word.** Agreement finds our
own faults, but the aim is that games run as on the console. When the two differ,
or a game does not run on the base:

- Find out which one is right: from a hardware test, from documentation of the
  hardware, or from what games need. The header and the base's own list of games
  can differ too, and either can be wrong.
- **When it is not the base, do what the hardware does.** Do not copy a known
  fault so that a comparison stays clean, and do not leave a game out because the
  base does. Other code needs its own license check; facts about hardware do not.
- Add a test for what is right that fails without the change. A comparison cannot
  be that test. Say in a comment and in the documentation that the port differs,
  and link to the source.
- **When nothing shows which is right, keep what the base does,** and say that it
  is not known.

**What the hardware leaves open is the base's choice too,** as with what is in each
memory at power-on. Say so in a comment. Port when the base does something,
and not only what it does: catching up too often or too late changes timing.

## 5. Port from the inside out

The CPU first, against traces and test programs. Then memory and the cartridge,
video, sound and input, and then the cartridges' special chips, those that the
most games use first. Each step:

- is small, builds, and is tested against the base;
- is committed on its own (with its `docs/hw/` page) once its tests pass, never bundled
  into one commit at launch;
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
([cores and front ends](frontends.md)), since the tests use it too. Now join the
core to forge's modes in its one binary: standalone, `--core` and the C API, and
then libretro, with forge's standard wrapping. Finish the
[base](commandments.md#the-base), and add the lab and the first results. Extras
of the original are not ported. [Test the app](playbooks/test-app.md) as a player
sees it.

**When there is an app,** add what its packages need (`packaging/linux/`), build and
start them on your own machine (`release/` in forge), and then add the release to
`.github/workflows/ci.yml`, after the checks:

```yaml
  release:
    needs: emulator
    permissions:
      contents: write
      id-token: write
      attestations: write
    uses: emuforge/forge/.github/workflows/emulator-release.yml@main
    with:
      macos: true
    # emuforge's key for the Android app, used only for a push to main.
    secrets: inherit
```

Each commit to main is then a pre-release that is named by the commit. Go through
[the commandments](commandments.md), and write in `docs/status.md` which ones it
does not keep yet. Then launch it.
