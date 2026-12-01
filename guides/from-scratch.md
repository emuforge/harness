# How an emulator is written from scratch

Most of our emulators are [ports](porting.md). An emulator can also be **our own
implementation, written from public documentation and tests**. An owner decides
which way it is, before any code.

It fits a console with good public documentation and test data, where a base's
design would have to be taken apart anyway, or where its license does not fit. It
does not fit where the knowledge is mostly in other emulators' code.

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
| **Used** | public hardware documentation, chip makers' public data sheets, measurements that people published, test data and programs whose license allows it, and what games do from outside |
| **Not used** | the source of another emulator of that console, in any language or form, whatever its license is (an HDL core is one too). Leaked or confidential documents. The console maker's ROMs and firmware, and disassemblies of them, which public documents can have in them |

- Facts are taken. Text, code and tables are not copied. **A table that is in the hardware
  is made from a published formula or measurement.** When only a dump or an
  emulator has it, the gap is marked in the code and in `docs/status.md`.
- Write these limits into the task of every agent that works on it, and pass them on
  to those that it starts. Keep emulators' checkouts away from where they work. One that
  is only run is in its own folder.
- What the console itself runs is replaced in
  [the same way as in a port](porting.md#what-the-console-itself-runs).

**When a part gets stuck,** show an owner what was tried. They can decide to port that
part alone from a source whose license fits. From then on it is a port of that part, as
[porting](porting.md) says, with its credit, its notice and its commit. Nobody reads that
source before the decision.

## License

**An owner chooses it, before any code:** GPL-3.0-or-later, or MPL-2.0. MPL-2.0 is
copyleft for each file. Others can use the core in their own work, and changes to its
files stay open.

With MPL-2.0:

- **Code under the GPL or LGPL cannot be ported into its files.** MIT, BSD, ISC, Zlib
  and Apache-2.0 can be, with their notices, and their files keep them. So can MPL-2.0.
- **The core's crates do not depend on forge,** which is GPL-3.0-or-later, or on
  anything else under the GPL. Otherwise nobody could use the core without the GPL. The
  app, the lab and tools for developers can use forge.
- **Programs with forge in them, such as the app, are given out under
  GPL-3.0-or-later as a whole.** The emulator's own files stay MPL-2.0 (it has no "Incompatible
  With Secondary Licenses" notice). The README, `ATTRIBUTION.md` and what is
  packaged say both, with both license texts.
- `COPYING` is the MPL's text, and `Cargo.toml` says `MPL-2.0`. `deny.toml` allows the GPL only
  for forge's crates, by name.
- **Savestates:** `forge-state` is GPL, so a core's crates cannot use it. Its state is
  plain data, and how it is written is decided before its first published build.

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

   The exact way comes first and stays. A shortcut is built when a count shows that it helps.
4. **Each part has its tests before it is joined:** test data for processors, with each
   bus cycle, and exact results for the rest.
5. **A playable game comes early,** then hardware in the order in which games use it.

## How it is tested

Use test data, test programs, movies, pictures, and people who play.

**Another emulator can be run as a reference, as a closed box,** when its license allows
it. Build it at one commit in its own folder, without reading or changing its source, and compare with
`forge-bench` ([how](playbooks/compare-with-base.md), with "reference" for "base"). What
is found about it is private. **It is never the proof:** when the two differ, hardware
tests and documentation decide. When these do not say, write that it is not
known. A difference can be found this way, but its cause is never looked up in the reference's
source. If it would need one of the console maker's files to run, that file is not used for this. Where our
replacement can be put in its place without reading the source, use that. Otherwise, leave the comparison out
and say so.

**It can take longer to become exact than a port,** as it has no known-good code to
compare with line by line. Movies lose sync until the timing is right. `docs/status.md`
says what was checked against the hardware's documentation or a test, and what was not.
