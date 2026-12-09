# How an emulator is written from scratch

Most of our emulators are [ports](porting.md). An emulator can also be **our own
implementation, written from public documentation and tests**. An owner decides
which way it is, before any code.

It fits a console with good public documentation and test data, where a base's
design would have to be taken apart anyway, or where its license does not fit. It
does not fit where the knowledge is mostly in other emulators' code. When that is so for
one part only, an owner can decide to [port that part](#a-part-that-is-ported).

**There is no base to port, so nothing is right because a base does it.** Each
rule rests on a document, a test or what games do, and its comment says which.
A guess is called a guess.

## What it is called

"Our own implementation, written from public documentation and tests." It is not
called a clean room: agents wrote it, and what they learned in their training
cannot be ruled out. `ATTRIBUTION.md` says so, with the documents and tests that it
rests on, and what was not used. It does not say that something was "never read".

## Sources

| | |
|---|---|
| **Used** | public hardware documentation, chip makers' public data sheets, measurements that people published, test data and programs (in the repository only when their license allows it, [below](#sources)), and what games do from outside |
| **Not used** | the source of another emulator of that console, in any language or form, whatever its license is (an HDL core is one too). Leaked or confidential documents. The bytes of the console maker's ROMs and firmware, and disassemblies of them, which public documents can have in them. The original running, from a developer's own dump, is watched only at its boundary ([how](firmware.md)) |

- **When a site checks or refuses one tool, do not switch to another.** Use a different source, or make a list
  of the pages, for the person to save from their browser if they want to.
- Facts are taken. Text, code and tables are not copied. **A table that is in the hardware
  is made from a published formula or measurement.** When only a dump or an
  emulator has it, the gap is marked in the code and in `docs/status.md`.
  **An owner can allow a published dump of such a table,** such as a chip's instruments read through its own debug mode,
  when nothing else has it and games need it. It is data in a crate of its own, credited to who read it out, and the survey
  says why. That is a decision for each table. The console maker's ROMs and firmware are never such a table.
- **A public document that says that it rests on another emulator's code** can be used, for facts, as any document.
  The code and `ATTRIBUTION.md` say that this part rests on an emulator's description and not on the hardware, and
  what games do checks it. Where a document only mentions in passing what an emulator does, that is not used.
- **A test without a license** can be run from a folder outside the repository, as processors' test data is
  (`$CHIP_TESTS`). It is never committed, and `ATTRIBUTION.md` credits it and says that it is not in the repository.
  Running a test copies nothing into our code. One that is committed needs a license that allows it.
- Write these limits into the task of every agent that works on it, and pass them on
  to those that it starts. Keep emulators' checkouts away from where they work. One that
  is only run is in its own folder.
- What the console itself runs is replaced in
  [the same way as in a port](porting.md#what-the-console-itself-runs).

### A part that is ported

**An owner can decide to port a part** from a source whose license fits, and the rest stays from scratch. When there is more
than one, each is a decision of its own, with its own reasons, crate and source:

- **from the start,** when the survey shows that public sources do not say enough for that part. It says what
  was looked for and where, what is missing, and which source would be ported. Then nobody has to get stuck first.
- **later, when a part gets stuck.** Show the owner what was tried.

Nobody reads that source's code before the decision. Its license, the notices at the top of its files, its README, its credits and
the names of its files can be read for it. From then on it is a port of that part, as [porting](porting.md) says, with
its credit, its notices and its commit:

- **It is a crate of its own,** with a small interface that is ours and written down first. With a license that fits the core's, it can
  be in the same repository. A part under the GPL next to an MPL-2.0 core is [different](#a-part-under-the-gpl-in-a-crate-of-its-own).
- **Those who port it do not write the parts that are from scratch, and the other way round.** Who writes those uses only its
  interface. Each port is a side of its own too, and reads nothing but its own source. Each agent's task says which side it is on.
- **Its source is the test for that part only.** A second version made from the same source, such as one for the CPU beside
  one for the GPU, finds faults of a driver or of the port. It does not find what the source has wrong: that needs the hardware.
- **Check the origin of each piece that is ported, and not only of the source as a whole.** A source can mix values of
  different origins. msemu's YM2413 instruments come from emu2413, whose author says that he estimated them from recordings;
  its three rhythm instruments are marked there as taken from another chip's ROM, read from its die. The one who ports it
  says so before it goes in, and the owner decides; there, those three are left silent.
- `ATTRIBUTION.md` and `docs/overview.md` say which part is ported and from what, and that the rest is our own implementation.

## License

**An owner chooses it, before any code:** GPL-3.0-or-later, or MPL-2.0. The same
choice is there for a [port](porting.md#2-the-license-before-any-code) of a base under
a permissive license, and what follows holds for it too. MPL-2.0 is
copyleft for each file. Others can use the core in their own work, and changes to its
files stay open.

With MPL-2.0:

- **Code under the GPL or LGPL cannot be ported into its files.** MIT, BSD, ISC, Zlib
  and Apache-2.0 can be, with their notices, and their files keep them. So can MPL-2.0.
- **Nothing under the GPL or LGPL is in what is published,** unless an owner allows it for one part (below). forge is MPL-2.0, so the core,
  the app and the lab can use it. Crates from elsewhere need a license that allows this, and `deny.toml` refuses the rest.
- `COPYING` is the MPL's text, and `Cargo.toml` says `MPL-2.0`.

### A part under the GPL, in a crate of its own

Where public sources are not enough for a part, such as a chip in some cartridges, an owner can allow one that is ported from
GPL-3.0-or-later code. **The core stays MPL-2.0, and what is built with that part is GPL-3.0-or-later as a whole.** That is so for a
compiled part too. A plugin that is loaded later does not reliably change it.

- **It is a crate in a repository of its own,** with its license, credits and notices. **It depends on the core, and never the other
  way round.** The core has an MPL interface for such parts, and names none of them. It is not a Cargo feature of the core, as one
  crate that turns it on would do so for a whole build.
- **The app and the lab give it to the core.** Their packages say that they are GPL-3.0-or-later, have its text and say where the source of all of it is.
  In `deny.toml`, only that crate is an exception.
- **The standard build has it, and all results and speeds are measured with it.** A build without it is for other projects, and has to
  say so. So this is no build option that changes results. It is part of the base, and no extra.
- **A state says which part made it.** A build without that part refuses the state.
- **`./harness sync` also clones that repository,** beside the MPL code. Who works on the MPL code does not open it, but for its README,
  credits, manifest and the names of its public functions.
- **Those who port it do not write the MPL code, and the other way round.** First check where the code is from: copied data of a
  chip, the maker's code or other emulators' code is not ported, whatever the license of the project says. **What a maintainer clearly
  says about how it was made is enough, unless something contradicts it.** Nobody can prove such a statement, so missing proof is no
  reason to stop. Credit it as theirs, and do not say that it was checked.

## How it is built

1. **Survey** the documentation, the test data and programs, what the console itself
   runs, the hardware that games use, and the movies there are, as for a port
   ([porting](porting.md#1-survey)). The license of each test is checked in its files.
2. **Write down what is between the parts first,** as types: who owns the clock, what
   each call costs in time, and how far one part can run before another. Then
   agents can write parts at the same time, each in its own crate. All crates are
   made before the first agent starts, so that no one's build stops another's.
3. **Design it for what a port gets late:** state that is plain data and can be saved
   at any cycle, lazy catch-up that gives the same result as running step by step (with
   a test that compares both), no allocation while it runs, and no threads.
   **Read what made the others fast before the parts are joined**
   ([optimize](playbooks/optimize.md), and the performance pages of
   [nesemu](https://github.com/emuforge/nesemu/blob/main/docs/performance.md) and
   [mdemu](https://github.com/emuforge/mdemu/blob/main/docs/performance.md)), and write it into the
   agents' tasks. Not doing work saved the most there, and that depends on how the parts meet:
   - one time of the next event to compare with, which can be too early and never too late;
   - parts that can be left alone, say when they could next be seen, and catch up over many steps in one call;
   - registers that can be compared, so that waits can be passed later;
   - frames without a picture or sound, where all that a game can see is the same.

   sgemu and msemu were written this way and still had these to fix, which took their cores to
   0.56 and 0.61 of the time, each frame the same
   ([sgemu](https://github.com/emuforge/sgemu/blob/main/docs/performance.md),
   [msemu](https://github.com/emuforge/msemu/blob/main/docs/performance.md)). Build them in from
   the start:
   - **Use forge's chips** where the console has them (a Z80, a 6502, the TMS9918A, the SN76489,
     the YM2413, the YM2149). They already do what follows, and a fix in one helps every emulator.
   - **Nothing may catch a lazy part up in every instruction.** A CPU that asked the video chip for
     `/INT` before each instruction made it catch up 3,500 to 5,700 times a frame, and so draw each
     line in pieces. The part says when it can next be seen (`forge-z80`'s `Bus::next_interrupt`),
     and nobody asks it before then.
   - **Count what makes a part catch up, by kind, in a few games.** Only what reads it back needs it:
     a status read, a register that changes the drawing, the frame's end. A write to video memory can
     wait in a queue and go in when the drawing reaches it (`forge-tms9918`).
   - **What cannot be avoided is cheap:** the rest of a line drawn as one span, a row of a tile's 8
     dots at once from its bit planes (`forge-planar`), and what registers give a sound chip's
     operators worked out once a batch, not for every sample.
   - **Look at the profile for calls in inner loops.** Inlining a video chip's fetch where its line
     loop calls it took a quarter of the time off, in a game that draws whole lines.
   - **The developer program can compare two builds from the start:** `verify`, `core`, `reload`,
     and `run` with `us` and `ram`, as forge's `tools/builds.py` uses them
     ([optimize](playbooks/optimize.md#what-it-needs)).
   - **The app turns colours into the screen's with a table,** and writes each dot once.

   The exact way comes first and stays. A shortcut is built when a count shows that it helps.
4. **Each part has its tests before it is joined:** test data for processors, with each
   bus cycle, and exact results for the rest. **Commit each milestone as its tests pass**
   (scaffold and license first, then CPU/bus, each hardware subsystem with its `docs/hw/`
   page, BIOS or firmware replacement, app/lab/packages, playtest fixes and each
   optimization pass) so the repository history records how the emulator was built.
5. **A playable game comes early,** then hardware in the order in which games use it.
6. **Write `docs/how-it-was-made.md`** before launch ([what is in it](documentation.md#how-it-was-made)),
   listed in `docs/SUMMARY.md` and `docs/README.md`.

## How it is tested

Use test data, test programs, movies, pictures, and people who play.

**Another emulator can be run as a reference, as a closed box,** when its license allows
it. Build it at one commit in its own folder, without reading or changing its source, and compare with
`forge-bench` ([how](playbooks/compare-with-base.md), with "reference" for "base"). What
is found about it is private. **It is never the proof:** when the two differ, hardware
tests and documentation decide. When these do not say, write that it is not
known. A difference can be found this way, but its cause is never looked up in the reference's
source. Where it needs one of the console maker's files to run, give it our replacement where that can be done
without reading the source, or a developer's own dump, to [watch the original](firmware.md#watching-the-original)
through what the reference offers its users. Otherwise, leave the comparison out and say so.

**It can take longer to become exact than a port,** as it has no known-good code to
compare with line by line. Movies lose sync until the timing is right. `docs/status.md`
says what was checked against the hardware's documentation or a test, and what was not.
