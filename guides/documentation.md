# Documentation

An emulator's documentation is a section of its site, at
`emuforge.org/emulators/<emulator>/docs/`. It has the same header as the
emulator's other pages, its contents at the side, and a search.

**The emulator's repository has only the Markdown, in `docs/`.** The site fetches
it and makes the pages, so a change to the site changes every emulator's
documentation at once. There is nothing to build or publish in the emulator's
repository, and nothing about how a page looks.

## How it is written

- **`docs/SUMMARY.md` has the contents.** A heading starts a part, and a list of
  links has the pages, in order. Every other `.md` file is in it once, but for
  `overview.md` ([below](#the-overview)). The first is `README.md`, the first page.
- **A page starts with its one `#` heading.** Headings have the same addresses as
  on GitHub, so that a link to one works in both places.
- **A link to another file is relative** (`hw/cpu.md#timing`). One to a file that is
  not in `docs/` (`../ROADMAP.md`) goes to GitHub, at the commit that the page is
  from. Anything else has its whole address.
- **There is no HTML.** The site shows it as text, as all of emuforge.org is one
  origin. Put something like `<file>` in backticks. Comments are left out.
- **Pictures are PNG, JPEG or WebP** files in `docs/`, up to 1 MiB each, and never
  SVG. What [the rules](rules.md) say about pictures is true here too.
- Names of files and folders have only letters, digits, `-`, `_` and `.`.
- **What games do is in the compatibility database, and never in the docs.** No page says which
  games were played, tested, start, run, stop or look wrong, or how many of a library did what:
  that is the database's, with its evidence, and the site shows it. Docs explain the console, the
  emulator and its features. A game is named only where it is the example of what hardware does,
  or the test of a feature.

## The overview

**`docs/overview.md` is what the emulator's own page says,** at
`emuforge.org/emulators/<emulator>/`. It is the first thing that people read. It is for people who
do not know the emulator, so it is short and plain. It is written like the other pages, but
it is not in `SUMMARY.md`. It has, in this order:

1. **Its `#` heading,** which is the page's heading: what the emulator is, in a few words.
2. **What it plays and from which files,** and a link to `status.md` for how far along it is. What games do
   is the site's, from the database.
3. **`## Where it comes from`:** the project that it was ported from, its authors, with credit and thanks,
   what came from it, and what came from elsewhere. For one that is [written from scratch](from-scratch.md),
   the documents and tests that it rests on, with the same thanks. `ATTRIBUTION.md` has all of it.
4. **`## What we added`:** the largest things first, and not everything. Examples are our own
   BIOS, speed, hardware that was corrected, and what agents found with the lab. Say what it
   means for a player, and link to the page that explains it.

- **Say that no BIOS is needed only where that sets the emulator apart:** where other emulators of the
  console ask the player for a BIOS, boot ROM or firmware, and ours has its own (the Mega CD, the 32X,
  the Xbox). For a console that has none, or one that emulators do without anyway (the NES, the SNES,
  the N64, the Master System), say nothing about it here, in the `README.md` or in `about`. That every
  core needs only the game is [a commandment](commandments.md), and the site says it for all of them.

- **All of it is true, and each number was measured.** Link to where it comes from.
  Say what a number does not show. Compare the emulator only with its own older builds:
  there is [no comparison with other projects](rules.md#code-and-credit). Look in the code
  before saying that something is never done.
- **The site adds what is the same for all emulators:** the buttons, how to start
  on that emulator with the harness, its results, and what emuforge is for. Do not write
  those here. The line under the heading is `about` in the database's `emulator.json`.

**Change it in the same piece of work when something big changes:** a kind of game, a
console add-on or a platform that works now or no longer does, a large gain in speed, a new
replacement for a proprietary file, a base that changed, or anything
that makes a sentence of it untrue. Smaller things go in `status.md` and `features.md` only.
**Read it before you say that a big piece of work is done.**

### Nightly and Stable

Nobody writes these links, and no build's name goes in `overview.md`, except as the source of a
number. **Nightly** goes to the pre-release of the newest commit that has one. **Stable** goes
to the newest version (cut by an owner with `./harness release`, using clean filenames without
commit SHAs; see [release](playbooks/release.md)), and is grey until there is one. The site's
build asks GitHub for both (`tools/builds.sh` there), triggered automatically after `CI` succeeds
(and on an hourly fallback timer). A member can also run `publish.yml` in `emuforge.github.io` by
hand ([how it fits together](system-map.md)).

## Standard page layout

Every emulator uses the same documentation structure (modeled on `xbemu` and `snesemu`) so players
and contributors find the same sections in every repository and on `emuforge.org`:

```markdown
# Summary

[<id>](README.md)

# Using and building

- [Using <id>](using.md)
- [Status](status.md)
- [Features](features.md)
- [Development](development.md)
- [Releasing](releasing.md)
- [Releases](releases.md)

# Design

- [Architecture](architecture.md)
- [Performance](performance.md)
- [Savestates](savestates.md)
- [How it was made](how-it-was-made.md)

# Hardware and formats

- [The hardware](hw/README.md)
- ...one page per major hardware subsystem, add-on, format, and built-in BIOS/firmware...
```

- **`docs/README.md`** is the landing index linking each section and summarizing the emulator, its
  license, and [Attribution](../ATTRIBUTION.md).
- **`docs/using.md`** covers running games (supported file formats, file picker, command-line
  options), controls (hotkeys and default gamepad/keyboard bindings), menu settings (values,
  defaults, and whether they apply live or on reset), the data directory layout, platform notes,
  and libretro / `forge-c` usage where applicable.
- **`docs/releasing.md`** documents CI workflows (`ci.yml`, `report.yml`), the exact release
  artifacts published for each platform, build provenance attestation (`gh attestation verify --signer-repo emuforge/forge`),
  and local release build commands. Keep it aligned with `.github/workflows/ci.yml` whenever a
  platform or packaging mode is added or changed.
- **`docs/releases.md`** holds the emulator's in-repo release notes (see
  [Release notes](#release-notes)).
- **`docs/savestates.md`** documents the savestate magic/header, compression, every ordered
  `forge-state` section (tag, version, owning crate, contents), save/load protocol, versioning and
  layout-test rules, and known limitations.
- **`docs/performance.md`** is written whenever an emulator undergoes an optimization pass (or
  documents baseline measurement commands). Omit it from `SUMMARY.md` only if the emulator has not
  yet been benchmarked or optimized.
- **`docs/how-it-was-made.md`** records owner decisions vs agent work, build order, verification
  methods, and caveats (see [How it was made](#how-it-was-made)).

**Keep all documentation in sync with the code.** Whenever hardware behavior, CLI options, menu
settings, savestate sections, CI release targets, or release milestones change, update the affected
pages in `docs/` in the same piece of work. Never leave placeholder or outdated platform claims
behind.

## Release notes

**`docs/releases.md` is the source of truth for every versioned release's notes.** Keeping release
notes inside `docs/` makes them readable on GitHub, publishes them automatically to
`emuforge.org/emulators/<emulator>/docs/releases/`, and lets `./harness release` populate the
annotated Git tag and GitHub Release body without manual copy-paste.

- **Order and headings:** Put the newest version at the top under a level-2 heading matching the
  version tag (`## 0.1.0`, or `## 0.1.0 - Alpha baseline`). Use `###` headings inside a release
  entry.
- **What each entry contains:**
  - Short summary of the milestone (for `0.1.0`, state clearly that it is an alpha baseline release).
  - Supported console models, add-ons, and game file formats.
  - Published platforms and packaging modes (standalone, libretro, `forge-c`, WebAssembly, etc.,
    matching `ci.yml` and `releasing.md`).
  - Implemented hardware subsystems, built-in clean-room BIOS/boot ROM/firmware (only call out
    "no BIOS needed" where other emulators ask for one), and notable features (savestates, rewind,
    fast-forward, controllers, extras).
  - Notable fixes, improvements, or breaking changes since the previous release (or baseline
    architecture highlights for `0.1.0`).
  - Known limitations and caveats, plus links to the rest of `docs/` (`using.md`, `status.md`,
    `features.md`, `architecture.md`, `releasing.md`) and the compatibility database on
    `emuforge.org`.
- **Same accuracy rules as every other doc page:** Write only what the code actually implements,
  never include per-game compatibility counts or game test outcomes (those live only in the
  compatibility database), and never compare against other projects.
- **Update before tagging:** Commit the `## <VERSION>` section to `docs/releases.md` on `main` and
  wait for `main` CI to pass before running `./harness release TARGET VERSION`, or give
  `--with-main` to send both at once ([release](playbooks/release.md)). By default,
  `./harness release` extracts the matching `## <VERSION>` section from `docs/releases.md` at that
  commit and refuses to tag if it is missing (unless `--notes FILE` is explicitly supplied).

## How the system is explained

People read these pages to learn how a console works, and to find their way in the code. **An emulator
that only has a status page does not explain itself.** mdemu had only that at first, and nothing said how its five
processors talk to each other.

- **`docs/architecture.md`** has the crates and apps table, the clocks and timing table, the order
  of things in a step or a frame, what each part can see of the others, who can hold up whom,
  what is left to run late and why nothing can see it, and the savestate sections and versions.
  A table has each pair of processors and chips, and where they meet.
- **`docs/hw/`** has a dedicated page for each main part: the processors and what each one sees
  (memory maps), the picture, sound, cartridges or discs, controllers, each add-on, each format,
  **and a dedicated page for any built-in BIOS, boot ROM or firmware replacement.** Each page has
  its register/memory map, its sources, and what is a guess or not emulated. **Where parts talk,
  go through an example step by step,** such as a sector's way from the disc to memory or how a
  cartridge frame decrypts at reset.
- **Write what the code does,** and read it for each sentence. Say where the facts are from,
  and what is a guess, an estimate or not emulated. Never use leaked documents, or code or data from a game or
  a console's ROM.
- **Say what stays true:** the order, what each part may see, and the console's own numbers. Do not
  name private functions, or count things that only this program does, as work on speed changes those.
  Why a shortcut is safe belongs in the page about performance.
- **A change to how parts run or talk changes its page in the same piece of work.** So does new hardware.

## How it was made

An emulator written [from scratch](from-scratch.md) (or one that replaces a console's
[BIOS or firmware](firmware.md)) also has `docs/how-it-was-made.md`, listed in `docs/SUMMARY.md`
and `docs/README.md`. It is for people who want to do the same for another console, or who want
to check how the emulator was built.

- **What the person decided, and what agents did:** a plain table separating owner decisions
  (license, architecture choices, ported parts, firmware boundary rules) from agent work.
- **How it was built, in order, with real examples:** the survey, shared chips added to `forge`,
  how each part was tested, bugs that tests or games caught, and any BIOS or firmware boundary
  observations.
- **What this can and cannot show:** be honest about what was measured, what has not been tested
  on real hardware or played to its end, and link to `ATTRIBUTION.md` and
  [from scratch](from-scratch.md).

## Status, development, and performance

- **`docs/status.md`** has four parts: **The console** (a table of hardware subsystems and what is
  implemented), **The app** (standalone settings, libretro, WebAssembly, lab, and dev tools),
  **Commandments not kept yet** (numbered against [the commandments](commandments.md)), and
  **Known gaps and guesses**. It never lists tested game counts, titles, or sweep outcomes—those
  belong only in the compatibility database.
- **`docs/development.md`** covers building and `tools/check.sh`, playing the standalone app (and
  building libretro/WebAssembly), running `<id>-dev` headless commands (including comparing two
  builds), running `<id>-lab`, and any external test programs with their licenses and hashes.
  **Only document flags, Cargo features, and subcommands that actually exist in the repository:**
  do not leave placeholder `firmware` or `compare` commands in place if `<id>-dev` does not
  implement them yet.
- **`docs/performance.md`** is written whenever an emulator undergoes an optimization pass (and
  listed in `SUMMARY.md`, `README.md`, and linked from `overview.md` and `development.md`). It
  contains a table of each optimization and why the output stays identical, how equivalence was
  verified (`verify`, `reload`, randomized/invariant tests), measured headless and whole-app
  numbers (naming the CPU, date, commit, and commands to reproduce), and what those numbers do
  not show.

## How it is checked

```
cargo install --locked --git https://github.com/emuforge/forge forge-docs
forge-docs check .
```

It is the code that the site makes the pages with, and `tools/check.sh` and CI run
it. It refuses a link that goes nowhere, a page that is not in the contents, a missing
overview, missing `architecture.md` or pages in `hw/`, and what else it can check of the above. To look at the pages, build the site with your `docs/` in it
(the [site's README](https://github.com/emuforge/emuforge.github.io#readme)).

## How it is published

- **A change on `main` is on the site once `CI` and `Report` finish.** `Report`
  dispatches `publish.yml` in `emuforge.github.io` automatically when `EMUFORGE_PUBLISH_APP_ID` and
  `EMUFORGE_PUBLISH_APP_KEY` are set, with an hourly [timer](system-map.md) as fallback. A member
  can also run `publish.yml` in `emuforge.github.io` by hand. Each page names its commit.
- **What is wrong with a page does not stop the site.** Its build says what it is: a
  bad link is only its text, and a page that cannot be read is left out. When an
  emulator's `docs/` cannot be fetched, the build fails and the site stays as it is.
- **Rustdoc is not published, and CI does not build it.** `docs/development.md` can say how to
  build it.

**Change how documentation works in forge** (`crates/forge-docs`) and the site, never
in one emulator ([change-shared](playbooks/change-shared.md)).
