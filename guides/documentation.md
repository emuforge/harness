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

## The overview

**`docs/overview.md` is what the emulator's own page says,** at
`emuforge.org/emulators/<emulator>/`. It is the first thing that people read. It is for people who
do not know the emulator, so it is short and plain. It is written like the other pages, but
it is not in `SUMMARY.md`. It has, in this order:

1. **Its `#` heading,** which is the page's heading: what the emulator is, in a few words.
2. **What it plays, from which files, and how far along it is,** with a link to `status.md`.
3. **`## Where it comes from`:** the project that it was ported from, its authors, with credit and thanks,
   what came from it, and what came from elsewhere. `ATTRIBUTION.md` has all of it.
4. **`## What we added`:** the largest things first, and not everything. Examples are our own
   BIOS, speed, hardware that was corrected, and what agents found with the lab. Say what it
   means for a player, and link to the page that explains it.

- **All of it is true, and each number was measured.** Link to where it comes from.
  Say what a number does not show. Compare the emulator only with its own older builds:
  there is [no comparison with other projects](rules.md#code-and-credit). Look in the code
  before saying that something is never done.
- **The site adds what is the same for all emulators:** the buttons, how to start
  on that emulator with the harness, its results, and what emuforge is for. Do not write
  those here. The line under the heading is `about` in the database's `emulator.json`.

**Change it in the same piece of work when something big changes:** a kind of game, a
console add-on or a platform that works now or no longer does, a large gain in speed, a new
replacement for a proprietary file, a base that changed, a large change in the results, or anything
that makes a sentence of it untrue. Smaller things go in `status.md` and `features.md` only.
**Read it before you say that a big piece of work is done.**

### Nightly and Stable

Nobody writes these links, and no build's name goes in `overview.md`, except as the source of a
number. **Nightly** goes to the pre-release of the newest commit that has one. **Stable** goes
to the newest version, and is grey until there is one. The site's build asks GitHub for both
(`tools/builds.sh` there). It runs after each CI run of an emulator that passed, which
`build-report.yml` in forge starts, and hourly ([how it fits together](system-map.md)).

## How it is checked

```
cargo install --locked --git https://github.com/emuforge/forge forge-docs
forge-docs check .
```

It is the code that the site makes the pages with, and `tools/check.sh` and CI run
it. It refuses a link that goes nowhere, a page that is not in the contents, a missing
overview, and what else it can check of the above. To look at the pages, build the site with your `docs/` in it
(the [site's README](https://github.com/emuforge/emuforge.github.io#readme)).

## How it is published

- **A change on `main` is on the site after its next build.** One follows the emulator's CI run when
  it passed ([with `SITE_TOKEN`](system-map.md)), and one is hourly. A
  member can run `publish.yml` in `emuforge.github.io`. Each page names its commit.
- **What is wrong with a page does not stop the site.** Its build says what it is: a
  bad link is only its text, and a page that cannot be read is left out. When an
  emulator's `docs/` cannot be fetched, the build fails and the site stays as it is.
- **Rustdoc is checked but not published.** Say in `docs/development.md` how to
  build it.

**Change how documentation works in forge** (`crates/forge-docs`) and the site, never
in one emulator ([change-shared](playbooks/change-shared.md)).
