# What an emulator has to be

MUST, SHOULD and MAY are as in RFC 2119. [xbemu](https://github.com/emuforge/xbemu)
is the worked example: when this is not clear, look at how it does it.
`./harness new` starts a repository in this shape. **[The ten
commandments](commandments.md) come first:** every core keeps them, and this page
has their details. xbemu does not keep all of them yet, and where it differs,
they win.

## What it is for

1. **Games run, and keep running.** A change that breaks a game is the worst
   kind of bug.
2. **Modest hardware, and lean from the core to the screen.** The core and the
   app in use are both measured, before and after a change made for speed
   ([lean](frontends.md#lean-from-the-core-to-the-screen)).
3. **A complete base, and a pure core.** Every core has the
   [base](commandments.md#the-base), and emulates all of the console's hardware
   that games use. `docs/features.md` lists both, and says of each whether it is
   done, planned, or not for this console and why. Everything else is an
   [extra](commandments.md#extras), a crate that plugs in.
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
- The core owns its settings, which are data, and its savestates. A setting
  applies at once where the console and the machine allow it.
- **It MUST be published as one binary for each platform, with four modes**
  ([modes](frontends.md#one-binary-four-modes)): standalone, `--core`, a library
  with the C API, and libretro. How it is started MUST be all that decides the
  mode. It MUST use forge's standard wrapping
  ([what can be one file](frontends.md#what-can-be-one-file)), and MUST NOT have
  an entry point, launcher or exports of its own. The launcher MUST NOT have
  emulator code.
- **It MUST have one [standard build](commandments.md#the-standard-build) for each
  platform,** which is the published one, and one command that makes it. No Cargo
  feature or environment variable may change what that build does or how fast it
  is. One command MUST measure it against the repository's standard, without
  anybody there. Switches for developers MUST be off by default, and MUST stop a
  measured run.
- **[Extras](commandments.md#extras) MUST be optional crates that plug in**
  ([how](frontends.md#extras)). They MAY be in the repository, under `extras/`,
  each with its own Cargo workspace and lock file. A core MUST NOT have an extra's
  code or depend on one, and the standard build MUST NOT have any. It SHOULD offer the shared plug points that make sense for it. They MUST be
  general, do nothing unless an extra uses them, and be measured to cost nothing
  while they are not used.
- **Standalone, it MUST be a minimal emulator:** a game on the command line, a
  window, sound, gamepads, and forge's menu overlay
  ([the menu](frontends.md#the-menu)). Its app MUST use `forge-app`, with all of
  [the basics](frontends.md#the-basics). In every other mode, the overlay and its keys MUST be off unless the
  front end asks for them, and the front end MUST be able to change every setting.
- **It MUST use the shared [button mapping](frontends.md#button-mapping)** in every
  mode, with a default for every controller. Any control can be mapped again. It
  MUST NOT have a mapping system of its own.
- It MUST be possible to unload a game and load another in the same process. A
  stepped core can also run more than once at a time.
- Savestates MUST use `forge-state`: sections with versions, and older ones are still
  read. A test records the layout of each, and a change takes a new version. A
  state MUST have all that can change and nothing of the game's file, and a new
  console MUST go on from it as the old one does. It names its game and shows
  damage, and one that cannot be used changes nothing. Values that could make the
  core panic are checked.
- **It MUST be deterministic where the console's design allows:** the same
  state and input give the same output, on every machine. So the core takes
  the RAM at power-on, its clock and any random numbers as settings, reads
  input where the console does, and can run with no limit on its speed.
  [Movies](movies.md) rest on it. So do rewind and fast forward, which every
  stepped core MUST have from forge, and extras such as netplay. A live core does
  not need them.
- It MUST NOT recognise a game to treat it specially where the hardware can be
  emulated. What a cartridge is (its mapper, its chips) is hardware.
- **It MUST meet the emuforge interface,** in Rust and C, so that anyone can build
  a front end on it. libretro is an adapter on the interface. Its code, and the
  other modes', is in forge for all cores, and a core MUST NOT have code for any
  one front end.
- `docs/status.md` MUST list each commandment that the core does not keep yet,
  and what is missing.
- Linux x86-64 comes first, and nothing may stand in the way of Windows, macOS,
  Android and ARM.

## The repository

- `AGENTS.md`, `README.md`, `ROADMAP.md`, `ATTRIBUTION.md`, `COPYING`, and
  `docs/` with at least `status.md`, `features.md` and `development.md`.
- **Every emulator MUST have the same checks,** in CI and on anybody's machine.
  `tools/check.sh` runs them all, and only some of them when it is given their names:

  | Part | What it checks |
  |---|---|
  | `format` | `cargo fmt` |
  | `clippy` | clippy, for all targets, with warnings as errors |
  | `tests` | all tests, also those of its tools |
  | `bins` | builds workspace binaries for the host and smoke-tests CLI entry points (`--version`, `--help`, `lab help`, `--install-libretro`) |
  | `licenses` | licenses, sources and security advisories (`cargo deny check`) |
  | `markdown` | that the site can use `docs/` (`forge-docs check .`) |

  **CI MUST run each part by its name, so that one that fails can be seen at once.** The jobs are
  **Format, clippy, tests** (each a step of its own, and then the Markdown) and **Licenses and
  advisories**. A build has **Name the build** (its commit's first seven letters), a job for each
  platform, and **Publish the pre-release**. forge's `emulator.yml` and `emulator-release.yml` have
  all of them. An emulator that needs more, such as a container, MAY have its own workflow, with these
  jobs and names, and it MUST run the same parts of `tools/check.sh`. A check is
  added to `tools/check.sh`, and never only to a workflow. **CI makes no documentation:** the
  site does. Rustdoc is not built or checked there.
- **Every core MUST export the emuforge C ABI (`forge-c` v0.2),** with its
  controller SVG, layout TOML, icon PNG, and canonical `identify` hook embedded
  via `forge_c::Assets`.
  - **A stepped core MUST dual-export both libretro and `forge-c` from one shared
    library:** `apps/<id>-libretro` calls both `forge_libretro::export!` and
    `forge_c::export!`. Its release publishes the dual-export library beside its
    standalone packages: `<id>-<build>-x86_64-linux-libretro.zip`,
    `<id>-<build>-arm64-android-libretro.zip`,
    `<id>-<build>-x86_64-windows-libretro.zip`, and
    `<id>-<build>-<kind>-macos-libretro.zip`, each with the library and its
    `.info`. forge's `release/` makes them, and the hub manifest advertises both
    `emuforge-c` and `libretro` capabilities.
  - **A live core (`Pace::Own`, such as `xbemu`) MUST export `forge-c` from
    `apps/<id>-core`:** forge's `release/` publishes `<id>-<build>-<platform>-core.zip`
    with capability `emuforge-c` so `emuforge/frontend` and other front ends can
    load and update it dynamically.
- **Frontend integration when launching or adding settings:** Cores expose one
  flat list of settings (Commandment 5) without embedding UI categories. Front
  ends own presentation. When launching a new emulator or adding core settings,
  update `emuforge/frontend` (`CATALOG` in `src/cores.rs`, folder aliases in
  `src/places.rs`, and category/description entries in `src/core_settings.rs`)
  so the app automatically downloads the core, categorizes its in-game menu, and
  renders its controller SVG.
- **A stepped, CPU-rendered core SHOULD also be a WebAssembly core:** `apps/<id>-wasm`, one
  line (`forge_wasm::export!(<id>::CORE)`) over the app's core
  ([WebAssembly](frontends.md#webassembly)). forge's `release/build-wasm.sh` and
  `emulator-release.yml` build it for `wasm32-unknown-unknown` (`+simd128`), verify zero Wasm
  host imports, and publish `<id>-<build>-wasm32.zip` (`<id>.wasm`, `<id>.json`,
  `emuforge-wasm.mjs`, `emuforge-wasm.d.ts`, `COPYING` and `ATTRIBUTION.md`). Live cores and
  Vulkan-only cores (`xbemu`, `n64emu`) leave it out and say so in their `docs/status.md`.
- **Its documentation MUST be a section of its site,** at
  `emuforge.org/emulators/<emulator>/docs/`, with the same header and colours as
  its other pages. **Its repository has only the Markdown,** and the site makes
  the pages. It MUST NOT have its own generator, theme or workflow for them, or
  publish pages of its own: those would keep an old header when the site's
  changes. How the Markdown is written is in [documentation](documentation.md).
- **Its documentation MUST explain its system,** and not only its status. `docs/architecture.md` says
  how the core is put together, which clocks there are, in which order parts run, and **how the
  processors and chips talk to each other and hold each other up.** `docs/hw/` has pages for each
  main part of the console, each add-on and each format of its games. nesemu, xbemu and mdemu are
  examples. `forge-docs check` refuses documentation without both. Pages are written
  [from the code, in the same piece of work](documentation.md#how-the-system-is-explained), and an
  emulator is not launched with only the template's.
- **It MUST have `docs/overview.md`,** which is what its own page on the site says: what it is,
  where it comes from, and the largest things that we added. **It MUST be changed in the same
  piece of work as something big** ([what is big](documentation.md#the-overview)). Its release
  links are made by the site, and MUST NOT be written by hand.
- **Its logo MUST follow emuforge's [logo standard](logos.md):** the shared `emu`, the
  console's letters built from its hardware, and none of its maker's branding. It
  is `<emulator>-text.svg`, `-icon.svg` and `-mark.svg` in `assets/logo/`. The site
  shows `<emulator>-text.svg`, and the README starts with it.
- **Its controller art and mapping layout MUST follow emuforge's [controller standard](controllers.md):**
  a brand-free vector drawing of the console's real controller (`<emulator>-controller.svg`)
  and its normalized button/axis coordinate layout (`<emulator>-layout.toml`) in
  `assets/controller/`, matching every entry in `Emulator::buttons` and `Console::axes`
  so front ends can render accurate interactive controller setup and live input gauges.
- **Its pages on the site MUST be its own:** its logo comes first, its icon and name
  are on the tab, and the colours come from its logo. All of them have the same
  header, with emuforge's logo at the top right as the link back
  ([its pages](logos.md#its-pages)). The site does this for every emulator whose
  logo follows the standard, and MUST NOT have code or style for one emulator.
- Every commit to main becomes one binary for each platform, which says its
  commit and can be verified. CI tests that file in every mode. On Linux, forge's
  `release/` makes the packages, on GitHub and on anybody's machine alike. It needs
  `packaging/linux/<emulator>.desktop` and `.png`. A build from a person's machine
  has `-local` in its version.
- Its checks and builds are a workflow called `CI`, and its `report.yml` calls
  forge's `build-report.yml` when that ends: each release has its CI report, and
  failed builds are seen too.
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

A lab on `forge-sweep` also has, for every stepped console:

- **`notes`:** what the core found in each run, which it gives as `Machine::notes`, such as the board or mapper
  of a cartridge whose board is not in a table. forge-sweep writes it beside each run with a hash of the state
  every second, and `notes` lists the runs that the core asks to be looked at. It is never published.
- **`steady`:** runs a game twice from power on, and from a state saved halfway, and fails if anything differs.
  Run it before a first sweep and after a change to savestates.
- **`Machine::start_button`:** a console whose Start only pauses, such as the SG-1000's and the Master System's
  pause button, says so, and the sweep never presses it.

**What identifies a title** is fixed when the database is made, since results
name it for good. Use the console's own id when it has one, as the Xbox does.
A cartridge has none: use the SHA-1 of the ROM's data, in lower case and
without a header that a dumper added (iNES, or a copier's 512 bytes). The
release is then `0`. Movies can name the hash of the whole file or an MD5, so
the lab works those out too, to find a game. The names in `titles.json` need a source whose license
allows it, or are written by hand.

*There:* the menu (`forge-menu`), what standalone apps share (`forge-app`: the
basics, the window, sound, the log, slots and files), savestates (`forge-state`),
CD images (`forge-disc`: CUE/BIN and CHD), the whole lab of a stepped console
(`forge-sweep`: an emulator gives it its list of games, what identifies one, and its core with its savestates. It measures
whether the controls work, and notes what somebody saw),
Linux packages (`release/`), and the comparison of a port with its base
(`forge-bench`) are in forge.

*Not there yet:* the interface for cores, its specification, the modes, and button
mapping other than its page in the menu are a draft ([order](frontends.md#order)).
For a stepped console, `forge-app`'s `standalone` is the whole app: an emulator gives it
a description of itself and its core. A core can also have the mouse and more keys,
for devices such as light guns. Its mapping is the same for all games and gamepads.
nesemu and mdemu use it. xbemu's app does not use these crates yet. The first stepped core makes them in forge, and
xbemu has an interface of its own until then. A result can
name the movie that ran a title to its end, but no lab plays movies. nesemu's developer program
does, and what knows no console of that belongs in forge. `forge-sweep` runs games
unattended, and mdemu's lab is the first on it. nesemu's lab has the same code, and xbemu's
has its own for running sessions, records and packing. Move them to it, and do not copy
it again ([change-shared](playbooks/change-shared.md)).

## Its place here

- The database is `<emulator>-compatibility` in forge's format.
- It is in no list. Nothing shared names one emulator.
