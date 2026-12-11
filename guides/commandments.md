# The ten commandments of an emuforge core

What makes a core an emuforge core. It emulates its console, and has **the
[base](#the-base): the features xbemu has, and button mapping.** Everything else is
an [extra](#extras): an optional crate that plugs in. So there is one
[standard build](#the-standard-build) of each core, whose speed can be measured
automatically.

**Every core keeps all ten.** One that is being built lists those it does not keep
yet in `docs/status.md`, with what is missing. It is not called complete, or
version 1.0, until there are none. The [spec](spec.md) and [cores and front
ends](frontends.md) have the details.

1. **It speaks emuforge's interface.** All that it can do is there, in Rust and C,
   and described as data. libretro is an adapter on it, the same for every core.
   No core has code for any one front end.
   ([interface](frontends.md#what-every-core-has))
2. **It is one binary for each platform.** How it is started makes it standalone,
   `--core`, a library or a libretro core. No mode has its own build. What wraps
   the core is forge's and the same for all, and no emulator writes its own.
   ([modes](frontends.md#one-binary-four-modes))
3. **It stands alone, and it steps aside.** Standalone, a game on the command line
   is enough to play, with a window, sound, gamepads and a simple menu overlay.
   **No BIOS, boot ROM, firmware or other proprietary file is ever needed:** where
   the console has one, our own replacement is part of the core, written from
   what the original is seen to do and never from its code ([how](firmware.md)).
   In every other mode the overlay is off unless the front end asks for it, and
   the front end controls every setting. ([who is in charge](frontends.md#one-binary-four-modes))
4. **It has emuforge's button mapping built in.** Any gamepad works at once, by the
   same standard layout in every core. Every button of every controller can be
   mapped again, in the menu and by any front end.
   ([button mapping](frontends.md#button-mapping))
5. **It has the whole base, and its settings are one flat list of data,**
   ordered by how often players use them (most-used at the top, obscure or
   advanced knobs at the bottom), with no "Advanced" submenus. The menu, the
   control channel, the C API and libretro's options are made from that list. A
   change applies while a game runs, unless the console or the machine makes that
   impossible. ([base](#the-base))
6. **It keeps what the player has.** Loading a savestate never loses save data. Where
   the console keeps that apart, as on a disk, it is left alone. Where the game
   also works with that memory, as in a cartridge, it is part of the state, and
   the save from before is copied first. Savestates have a version, and newer builds read older
   ones. Games can be unloaded and loaded again in one process.
7. **It emulates the hardware and never the game.** No game is recognised to treat
   it specially. Where the console's design allows, it is deterministic: the same
   state and input give the same output on every machine.
8. **It is pure and lean, and its speed is a standard.** It has the base and the
   plug points. Extras are optional crates that are not written into it. It has
   one [standard build](#the-standard-build), and an automatic test of its speed.
   It is made for modest hardware and measured in use, in each mode, from
   the core to the screen. What is not used costs nothing. ([extras](#extras),
   [lean](frontends.md#lean-from-the-core-to-the-screen))
9. **It proves what it says.** It has a lab, a public record of what games do, and a
   test for each fix. One command runs every check, and the published binary is
   tested in every mode. A port is compared with its base
   ([how](playbooks/compare-with-base.md)). One that is
   [written from scratch](from-scratch.md) is tested against documentation, test data and test programs. Its app is tested as a player sees
   it ([how](playbooks/test-app.md)). A game that worked keeps working.
10. **It is Rust, free and honest about its origins.** It is
    GPL-3.0-or-later, or GPL-3.0-only where code that it ports asks for that. One
    that is [written from scratch](from-scratch.md#license), or ported from a base
    under a permissive license (MIT, BSD, ISC, Zlib, Apache-2.0 or MPL-2.0), can be
    MPL-2.0. Each license is checked before any code is ported, and everyone whose
    work is in it is credited. Any C or C++ left is on its way to Rust.

## The base

It is what xbemu has, and button mapping. A core with a replay standard also has
rewind and fast forward. Nothing in the first table is left out. What is in the
second is there when its row applies.

| Every core | |
|---|---|
| **Starting** | A game straight from its file, on the command line, in the console's usual formats. `--fullscreen`, `--state`, `--data-dir`, `--log`, `--version` and `--help`. For unattended runs, `--frames`, `--screenshot-at` and `--screenshot-dir` |
| **Menu** | One overlay, forge's `forge-menu`, used with a gamepad or the keyboard ([how it works](frontends.md#the-menu)). It pauses the game and has savestates, the controls, every setting, reset and quit |
| **Picture** | A window or fullscreen, the aspect ratio, integer scaling, VSync, the frame rate on screen, and screenshots |
| **Sound** | The console's sound on the host's device, and volume |
| **Input** | Gamepad-first: gamepads on every port, plugged in at any time, and the keyboard, with the standard [button mapping](frontends.md#button-mapping), plus best-effort light gun support where the console had one |
| **Saves** | The console's own saves. Ten savestate slots for each game, with pictures, from the menu and keys. A game can start from a state |
| **Settings** | One flat list ordered by how often players use them (no "Advanced" submenus), kept between runs, and changed while a game runs where that is possible |

| Where it applies | |
|---|---|
| **The core has a replay standard:** it is [stepped](frontends.md#two-kinds-of-core), made for accuracy, and tested by playing back movies (NES, SNES and others like them) | Rewind and fast forward |
| **The console draws in 3D** | Render scale, antialiasing (FXAA) and anisotropic filtering, as in xbemu |
| **It has a widescreen setting of its own** | That setting |
| **Its controllers rumble** | Rumble, with a setting to turn it off. It stops while the menu is open |
| **It has a disc or disk drive** | The drive's own speed, or fast loading |
| **There is more than one way to run its CPU** | A choice of them, and `--cpu` |
| **It needs much of the machine** | Asking the host for its performance profile, where it has one |

The standard keys are the same everywhere and can be mapped again: F1, Escape or
`guide` for the menu, F2 and F4 to save and load a state, F6 and F7 for the slot,
F11, Alt+Enter or a double click for fullscreen, and F12 for a screenshot
([the basics](frontends.md#the-basics)). Like the window, the gamepads and the
command line, they are forge's standalone mode. They are not code in a core.

**Rewind and fast forward** are built on the same stepping, savestates and
determinism as the replay standard. They are written once, in forge, for all
stepped cores, and are in the standard build (*not there yet:* they come with the
first stepped core). Rewind is a setting that is off at first, since it
keeps states as the game runs. The speed standard measures the core with it off,
and rewind by itself. They are not needed on a live core, such as one for the Xbox
or PS2, which has no replay standard.

**Emulating the console's hardware is always the core's work:** its regions,
cartridge chips, controllers and other devices, and all that its games use.

**Settings are one flat list,** ordered by how often players use them: most-used
settings at the top, obscure or advanced knobs at the bottom. There are no
"Advanced" submenus (Controls / button mapping is the standard submenu exception).
The core exposes the knobs as data; front ends decide how to group and present
them ([the menu](frontends.md#the-menu)).

**Input is gamepad-first:** gamepads and the keyboard, plus best-effort light gun
support where the console had one. Cores do not include custom USB or HID drivers
for exotic physical hardware.

**No in-core ROM patching or randomizer UIs.** Cores run the game content as
given. Patching and randomizers belong in front ends or launchers, supported by
the control socket and memory API ([the session and its control](frontends.md#the-session-and-its-control)).

## The standard build

**A core's speed can be held to a standard only if everybody measures the same
thing.** With many options, each combination is another emulator, and nobody can
test them all. So there is one:

- **One build for each platform,** made by one command. It is what is published,
  and what CI, the lab and benchmarks use. The toolchain, lock file, profile,
  compiler flags and target CPU are fixed in the repository.
- **No build option changes what the core does or how fast it is:** no Cargo feature and
  no environment variable. The base and the plug points are always in it. **The extras that
  an owner added are in it too,** each behind a Cargo feature of the app that is on by default,
  so that anybody can build without it ([below](#extras)). Every default-built extra is disabled
  by default and must keep the **zero-cost guarantee**: zero measurable impact on core
  performance when disabled. No build without them is published.
  What differs between platforms is decided by the platform.
- **A crate that the base needs is always in it,** also when it has a repository and a license of its own, as
  [a part under the GPL](from-scratch.md#a-part-under-the-gpl-in-a-crate-of-its-own) has. It is no extra. The app and the lab give
  it to the core.
- **Few settings change its speed.** They are in the base, and a benchmark uses
  fixed values for them, which it records.
- **Switches that development or sweeps need are kept,** such as one that also runs
  the exact code beside the fast code and compares them. They are the one exception
  to "no Cargo feature". They are off by default, documented with the tests, and in
  no build that is published. A measured run refuses to start when one is set.
- **The standard is in the repository:** the work that is measured, the settings,
  the kind of machine, and the limits, which an owner sets. One command runs it
  without anybody there, and says pass or fail. Its result names the commit, the
  work, the settings and the machine.
- **A build is compared with the one before** on the same machine, with what
  changes from run to run measured first. One that is slower by more than that,
  or over a limit, fails.
- **The work can be repeated.** For a stepped core it is
  [movies and test programs](movies.md#the-benchmark), with instructions counted
  where the machine can. A live core is never quite the same twice, so it takes
  more runs, and says how sure it is. CI uses only what its licenses allow, and
  what needs a person's games runs on their machine.

*Not there yet:* no core has an automatic standard. The first stepped core makes
the shared part in forge.

## Extras

**Extras are welcome, as crates that plug in.** The core stays pure, and players
add what they want. What changes, improves or adds to the console or its games is
an extra, unless it is in the base. For example:

- **Picture:** HD textures, shaders, CRT filters, other scalers (such as FSR),
  custom palettes, and widescreen that the console does not have.
- **Speed and time:** frame rates that the console does not have, overclocking,
  and run-ahead.
- **Games:** cheats, mods, and patches applied as a game is loaded.
- **Around the game:** netplay, achievements and recording.

How they plug in ([the plug points](frontends.md#extras)):

- **An extra is an optional crate of its own.** It can be in an emulator's
  repository, in `extras/<name>`, or in any other, and be emuforge's or
  anybody's. What matters is that it is not written into the core, and that it can be
  left out. It is written for the shared interface where there is one, and works
  with every core that has the plug points it needs.
- **An extra that an owner adds to one of our emulators is in what we publish.** It is a
  member of the emulator's workspace, and the app has it through a Cargo feature that is on
  by default: CI's builds have it, and no build without it is published. Owner-approved
  default-built extras ship in standalone, in WebAssembly (where CPU / pure-Rust code works),
  and selectively in libretro: system-specific extras (such as palettes, LCD color correction,
  overscan, sprite limits, MSU-1, MD+ and HDNes) are built into the libretro crate too, while
  extras that RetroArch provides natively (such as GPU shaders, cheats, rewind and rollback
  netplay) are skipped there. The feature is the
  switch that leaves it out, for anybody who builds the emulator without it. This keeps
  extras pluggable, so that others can take ours out or add their own. Any other extra in
  an emulator's repository has **its own Cargo workspace and lock file**, so that it cannot
  change the core's dependencies or their features, and is built and checked by itself.
- **It plugs in without changing or building the core again.** The published
  binary can load it, and a front end can load it or have it as a Rust crate.
  forge's standard wrapping makes both from the same crate.
- **The core has the interfaces to hook into, and never an extra's code.** Nothing in
  `crates/` depends on an extra; only the app does, through its feature. **Zero-cost
  guarantee:** a default-built extra is disabled by default, does nothing until the player
  chooses it, and must have zero measurable impact on core performance while disabled. The
  published binary loads no other extra unless it is told to. Without them, or with them
  disabled, a player has only the console, and the plug points cost nothing that can be
  measured.
- **An extra can read data that the player gives it,** such as palettes, from a folder of
  its own in the app's data folder, which forge lists as the choices of a setting
  (`Values::Files`). Data only: no code is ever loaded from a folder.
- **A plug point is general.** It knows no extra and no game, and is in the shared
  interface. Some, such as replacing a texture, need a place inside the core. When
  an extra needs a new one, it is added for every core where it makes sense, and
  an owner decides.
- **What is for one game stays in the extra.** Commandment 7 still holds for the
  core.
- **Results come from the core without extras at work.** The lab has none in it, and
  movies that test the core, its benchmarks and the compatibility database use none. An
  extra that is built into the app is left at its default, which does nothing. A program
  that has other extras linked in is another build, and its speed is not the core's. A
  problem is the core's when it happens without them. Otherwise, it goes to the extra.

When it is not clear which it is, it is an extra. An owner decides whether
something joins the base. If it does, every core gets it.

## Changing this

**To change this page,** an owner decides. Say which cores no longer keep it, and
update their `docs/status.md` in the same piece of work
([change-shared](playbooks/change-shared.md)).
