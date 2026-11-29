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
  links has the pages, in order. Every other `.md` file is in it once. The first
  is `README.md`, the first page.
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

## How it is checked

```
cargo install --locked --git https://github.com/emuforge/forge forge-docs
forge-docs check .
```

It is the code that the site makes the pages with, and `tools/check.sh` and CI run
it. It refuses a link that goes nowhere, a page that is not in the contents, and
everything above. To look at the pages, build the site with your `docs/` in it
(the [site's README](https://github.com/emuforge/emuforge.github.io#readme)).

## How it is published

- **A change on `main` is on the site after its next build,** which is hourly. A
  member can run `publish.yml` in `emuforge.github.io`. Each page names its commit.
- **What is wrong with a page does not stop the site.** Its build says what it is: a
  bad link is only its text, and a page that cannot be read is left out. When an
  emulator's `docs/` cannot be fetched, the build fails and the site stays as it is.
- **Rustdoc is checked but not published.** Say in `docs/development.md` how to
  build it.

**Change how documentation works in forge** (`crates/forge-docs`) and the site, never
in one emulator ([change-shared](playbooks/change-shared.md)).
