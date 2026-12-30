# Logos

Every emulator's logo is its name, drawn in the same way, so that they look like
one family. `emu` is the same in all of them. **The console's letters are what
changes:** they are built from the console's hardware.

| | `emu` | The console's letters |
|---|---|---|
| xbemu | off-white | `xb` in green, with the `x` cut into bars |
| mdemu | off-white | `md` as solid metal with polished sides, as the metal plates that shield the 32X. Behind it is a plain grid, and the VDP draws with square tiles |
| snesemu | off-white | `snes` cut out of the console's case, in its two greys, with its two purple switches |
| nesemu | off-white | `nes` cut out of the front-loading console, in its two greys. The power light is the foot of the `n` |
| n64emu | off-white | `n64` in the front of the console's case, in its two greys, with its red light. The `6` is on a plate where the badge is, raised above the `n` and the `4`, and the gaps are wider. The mark is `64` on the plate |
| msemu | off-white | `ms` cut out of a box in the red of the Master System's control panel, with sharp corners like its square buttons. The box ends in a point to the right, like the console's "power on" arrow |
| sgemu | off-white | `sg` in blue on a silver box, as the SG-1000's case, with its red and blue stripes under the letters |
| cvemu | off-white | `cv` in a rainbow that runs from top to bottom, on the silver face of the controller's knob, with a grey bevel around it. The knob has no thin rings, which break up when the logo is small |
| gbemu | off-white | `gb` in the dark dots of the Game Boy's pea-green screen, set in its grey case, which is on its side with its one big round corner |
| emuserver | off-white, and first | `server` cut out of three units in a rack, in its three greys, each with its status light. The mark is a controller's cross made of the three units |
| wasmemu | off-white | `wasm` cut out of a sky-cyan browser viewport pane under a slate title bar with three window control dots. The mark is `wa` in the viewport |

## The console's letters

- **One idea, from the hardware:** its case, a controller, a port, a light, a
  cartridge or how it draws. It can be said in one sentence.
- **It is part of the letters,** and not a picture beside them. A part can be a
  stroke of a letter, cut it, or be what the letters are cut out of. One letter
  can have the idea, or all of them.
- **Colours from the hardware,** one to three of them. The console's part must
  stand apart from `emu`, and from the other emulators' logos.
- **A frame** is optional. Its shape comes from the hardware, and it goes around
  the console's letters and never around `emu`.
- **It still reads as the name,** in lower case. If a letter can be taken for
  another, change the idea.
- **A plain pattern** behind the letters is fine, when it is a common one such as a square grid.
  It is drawn from nothing, is behind the console's letters and never behind
  `emu`, and nothing else of the maker's packaging comes with it. It stops a little
  before the letters, is not between or in them, and is drawn after them, so that its colour
  is not taken for the main one ([its pages](#its-pages)).
- **Flat shapes, or a material.** Linear gradients are only for a material from the
  hardware, such as metal, and are looked at small and with `librsvg` before one is
  chosen. **A rainbow is a colour, and nobody's branding:** it can colour the letters as a
  gradient, as cvemu's does (an owner's decision, 2026-12-05), when the letters are our own
  and are not the maker's lettering. Under each shape with a gradient is the same shape in
  a flat colour, which the site reads. The main colours are flat shapes too, as the site reads those. There are no
  filters, shadows or textures.

## What is never used

**Nothing from a console maker's branding or a game:** no logo, emblem, lettering,
mascot, character or art. That is also true when it is redrawn, recoloured, cut
or used in part, and of a frame that people know a maker by, such as Nintendo's
oval. These are trademarks and other people's work, and a logo with one looks
like the maker's own product. A console's shape, parts and colours can inspire
a logo, but it must not look official.

When somebody asks for one, say why not and draw something from the hardware.
Each logo is drawn from nothing, not traced, and no font or other art is used
without a license that allows it and credit in `ATTRIBUTION.md`.

## The drawing

Measures are in the units of the `viewBox`.

- **`emu` is [`templates/logo/emu.svg`](../templates/logo/emu.svg),** with its shapes
  unchanged. Move it as a whole, and do not scale or draw it again. Its colour
  is an off-white, and can lean a little towards the console's colours
  (`#EEF5E8` in xbemu, `#F3F1EC` in nesemu).
- **The console's letters are on the same grid:** 41.83 high without what goes
  above, upright strokes about 11 wide, level ones about 9.4, and corners cut at
  about 45 degrees by about 9, not rounded. Letters have the same baseline as
  `emu` and gaps of about 8. After a frame, the gap is about 10.
- **The panel** is 120 high with corners of 26, and nearly black. It can lean
  towards the console's colours. There is 28 to 30 to its left and right edges.
  Its width follows from the name.

## The files

In the emulator's `assets/logo/`:

| File | What | `viewBox` |
|---|---|---|
| `<emulator>-text.svg` | the whole name on its panel, for the README and the site | 120 high |
| `<emulator>-icon.svg` | the mark on a dark tile, for the app: 112 wide, 4 from each edge, corners of 26 and a thin edge of 2 | `0 0 120 120` |
| `<emulator>-mark.svg` | the same mark, with no tile and nothing behind it | square, or cropped to the mark |

- **The mark is the console's letters, such as `md`,** with the idea and any frame, and
  not only the first one. One letter would soon be two emulators': other consoles
  start with an `m` too. The marks of xbemu and nesemu are from before this, and
  have one letter. snesemu's has `sn`, as an owner chose.
- Each is one small SVG with `aria-label` set to the emulator's name. It has paths
  and simple shapes only, with any linear gradients in the same file: no text, fonts,
  scripts, filters, pictures or links to anything else.
  The site draws `-text.svg` with `rsvg-convert`. An emulator without one has
  its name in text.
- `-text.svg` has `height="192"`, and the icon is 192 by 192.
- The README starts with it, in place of the `# <emulator>` heading, keeping the rest of
  `templates/emulator/README.md` (description, links to docs, compatibility and the harness,
  credits and own-games note, and license):

  ```html
  <p align="center">
    <img src="assets/logo/<emulator>-text.svg" alt="<emulator>" width="420">
  </p>
  ```

- Icons for apps are made from `-icon.svg`, and never drawn again: on Linux, a PNG
  of 256 pixels in `packaging/linux/`, and on macOS, `packaging/macos/<emulator>.icns`.
  They are made when there is packaging, and again when the logo changes. The app's library
  builds the PNG in (`DESKTOP`), for its window and for front ends, which show it.

## Its pages

**Choosing an emulator on emuforge.org goes to that emulator's site.** Its pages
must not look like emuforge's with another name on them:

- **Its logo comes first,** at the top left, and goes to the emulator's first page.
- **emuforge's logo is the link back,** smaller and at the top right. It goes to
  emuforge.org. The footer has a link in text too.
- **The header changes once,** on the way from emuforge to the emulator. It is the
  same on all of the emulator's pages, from the first one to the documentation:
  the same logos, links, sizes and places. Only the mark on the current link moves.
- **The tab has its name and its icon,** not emuforge's.
- **The page's colours come from its logo,** for a light and a dark system alike:

| In `-text.svg` | On its pages |
|---|---|
| the panel | the page, so that the logo has no edge |
| `emu` | the text |
| the console's first colour | links, the main button, and most of the band under the header |
| its most vivid colour | what is selected, and the outline of what has the focus |
| one that is neither, if there is one | lines |

With one colour, it is used for all three. A colour that is hard to read as text
is moved towards `emu`'s. **What a game's state is called and its colour stay the
same** for every emulator, as they have a meaning.

The site reads the colours from `-text.svg` at each build. **They are not written
anywhere else,** and the site has no code or style for one emulator. So in
`-text.svg`:

- The panel is the first `rect`, and `emu` is one `path` with the shared shape.
- Each shape has its own `fill="#RRGGBB"`, and not from a group or a `style`.
- The console's main colour is drawn first. Up to three are used, in the order
  that they are drawn. What is cut out has the panel's colour.

When the site cannot read a logo this way, its build says so, and the pages keep
the emulator's name and logo with emuforge's colours. That is to be fixed in the
logo. All of this is true of the [documentation](documentation.md) too.

## How one is chosen

1. **Look at the hardware** and write down what people know it by. List the
   maker's branding too, so that none of it is used.
2. **Draw several ideas,** three or more, each with its icon. Nothing goes into
   a repository yet.
3. **Show them together,** next to the other emulators' logos, on a light and a
   dark ground. Say which you would choose, and why.
4. **Look at each one small:** the name 64 and 88 pixels high, as on the site, and
   the icon at 16, 24, 32 and 48. The letters must still read. Say which details
   are lost. Look at it large too, on a page in its colours ([its pages](#its-pages)).
5. **An owner chooses.** Then make the three files, look at them once more, put the
   logo in the README, run the repository's checks and commit it.

A logo is chosen before the launch, and later changes are made the same way. If it
needs something new that the next logo will need too, add it here.
