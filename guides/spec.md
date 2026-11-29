# What an emulator has to be

MUST, SHOULD and MAY are as in RFC 2119. [xbemu](https://github.com/emuforge/xbemu)
is the worked example: when this is not clear, look at how it does it.
`./harness new` starts a repository in this shape.

## What it is for

1. **Games run, and keep running.** A change that breaks a game is the worst
   kind of bug.
2. **Modest hardware.** It is measured before and after a change made for speed.
3. **What players of that console expect.** `docs/features.md` has every feature
   that established emulators of the console have, and for each: done, planned,
   or left out and why. Nothing common is forgotten without saying so.
4. **Agents and people can maintain it.** The documentation says what is true,
   the tests say what must stay true, and one command checks both.

## The code

- It MUST be Rust, with `#![forbid(unsafe_code)]` in every crate where that is
  possible. `unsafe` is in named crates, each use with its reason. C or C++ MAY
  be used while it is being ported, behind one narrow interface.
- **It MUST be a core that others can build on** ([cores and front
  ends](frontends.md)): a library with no window, sound device, gamepad or file
  dialog. A stepped core has no threads or clock of its own either. Front ends
  are thin, and ours uses nothing that others cannot.
- The core owns its settings, which are data, and its savestates. It MAY have a
  menu (one simple screen, used with a gamepad), which a front end can turn
  off. A setting applies at once where the console allows it.
- It MUST be possible to unload a game and load another in the same process. A
  stepped core can also run more than once at a time.
- Savestates MUST have a version, and older ones are still read.
- **It MUST be deterministic where the console's design allows:** the same
  state and input give the same output, on every machine. So the core takes
  the RAM at power-on, its clock and any random numbers as settings, reads
  input where the console does, and can run with no limit on its speed.
  [Movies](movies.md), rewinding, run-ahead and netplay rest on it.
- It MUST NOT recognise a game to treat it specially where the hardware can be
  emulated. What a cartridge is (its mapper, its chips) is hardware.
- **Every core is also a libretro core,** and works in our simple front end. Both
  use shells that forge has for all cores. Where a core cannot do that yet,
  `docs/status.md` says what is in the way. Linux x86-64 comes
  first, and nothing may stand in the way of Windows, macOS, Android and ARM.

## The repository

- `AGENTS.md`, `README.md`, `ROADMAP.md`, `ATTRIBUTION.md`, `COPYING`, and
  `docs/` with at least `status.md`, `features.md` and `development.md`.
- `tools/check.sh` runs everything CI runs: formatting, clippy with warnings as
  errors, the tests, licenses and advisories (`cargo deny`), and the
  documentation.
- The documentation is published at `emuforge.org/<emulator>/`, and
  `assets/logo/<emulator>-text.svg` is the logo the site shows.
- Every commit to main becomes a build that says its commit and can be verified.
- Tests name what must be true. A fix comes with a test that fails without it.
  Accuracy rests on test programs where there are some, and they run in CI when
  their licenses allow it. Tests that need a person's own game pass with a note
  when it is not there.

## The lab

`apps/<emulator>-lab`, on `forge-lab`. It MUST:

- run without a window, sound or gamepad, each title in its own process with a
  time limit;
- have `sweep`, `summary` and `pack` as xbemu's does, since `./harness` calls
  them;
- refuse the titles forge blocks, change no game file, and publish only what
  `pack` writes, from a build without local changes.

For a deterministic console it MUST also play back [movies](movies.md): at any
speed, several at a time, with a hash of the state as they go, the frame at
which one loses sync, and their cost in instructions and time. They are its
main test of games and its main benchmark.

It SHOULD have `serve` and `ask`, so that an agent can drive a title that is
paused while it thinks. Where the core can run faster than the console, a
sweep SHOULD.

**What identifies a title** is fixed when the database is made, since results
name it for good. Use the console's own id when it has one, as the Xbox does.
A cartridge has none: use the SHA-1 of the ROM's data, in lower case and
without a header that a dumper added (iNES, or a copier's 512 bytes). The
release is then `0`. Movies can name the hash of the whole file or an MD5, so
the lab works those out too, to find a game. The names in `titles.json` need a source whose license
allows it, or are written by hand.

*Not there yet:* the interface for cores and its shells are a draft
([order](frontends.md#order)). The first stepped core makes them in forge, and
xbemu has an interface of its own until then. Nothing plays
movies, and the results format has no place for
them. The first deterministic emulator adds both to forge. Running sessions, records and packing are still in
`apps/xbemu-lab`, and little of them is about the Xbox. The second emulator's
lab moves that into forge, behind an adapter, and does not copy it
([change-shared](playbooks/change-shared.md)).

## Its place here

- The database is `<emulator>-compatibility` in forge's format.
- It is in no list. Nothing shared names one emulator.
