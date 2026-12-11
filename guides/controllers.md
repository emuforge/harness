# Controllers

Every emulator ships a clean, brand-free vector drawing of its console's primary
controller and a layout file describing where every button, stick, and trigger
sits on that drawing. Front ends use these two files to show the real console's
controller when a player configures controls, highlights live presses, calibrates
analog sticks and triggers, or runs a guided button-mapping pass.

This standard parallels [logos](logos.md): every emulator follows one format so
any front end can render any console's controller without writing per-console
drawing code.

## What is drawn (and what is never used)

- **Look like the real hardware.** Players rely on the silhouette, proportions,
  face-button arrangement, D-pad style, prong geometry, and color accents as
  visual reference points when mapping their own gamepad or keyboard.
  For example, the NES controller is a crisp rectangle with a dark inset
  faceplate, cross D-pad, horizontal Select/Start pills, and round red B/A
  buttons; the N64 controller is its unmistakable three-prong shape with center
  analog stick and four C-buttons; the 6-button Mega Drive pad has its curved
  shell, floating circular D-pad, and 2x3 button arc.
- **No manufacturer branding.** Follow the same IP rule as [logos](logos.md#what-is-never-used):
  zero console-maker wordmarks, logos, emblems, trademarks, or copyrighted
  artwork. Plain functional labels on buttons (`A`, `B`, `X`, `Y`, `1`, `2`,
  `L`, `R`, `Z`, `START`, `SELECT`, `MODE`, `C`) are allowed when rendered in
  simple geometric paths or by the front end.
- **Original vector art only.** Draw each SVG from scratch as simple SVG paths
  and shapes (no embedded raster images, no external fonts, no scripts, no
  filters or drop-shadow blurs).

## The files

In the emulator's `assets/controller/`:

| File | What |
|---|---|
| `<emulator>-controller.svg` | The console's primary controller silhouette on `viewBox="0 0 400 260"` |
| `<emulator>-layout.toml` | Normalized `(x, y)` coordinates, shapes, and labels for every control in `Emulator::buttons` and `Console::axes` |

Where a console has a second major controller (for example, a 3-button pad
beside a 6-button pad, or a handheld variant), additional pairs MAY be added as
`<emulator>-<variant>-controller.svg` and `<emulator>-<variant>-layout.toml`.

## The SVG (`<emulator>-controller.svg`)

- **Canvas:** `viewBox="0 0 400 260"` with transparent background, centered
  inside the frame. **Never squash or distort a tall controller's proportions**
  to force long handles into the frame: draw the controller at true hardware
  proportions and apply a crisp straight horizontal bottom cutoff (e.g. clipped
  at `y=248` with a clean bottom edge line, as on the N64 three-prong trident).
  Accurate proportions matter far more than showing empty grip plastic at the bottom.
- **Theme-safe styling:** Use crisp dark-UI-friendly fills and strokes (body in
  neutral charcoal/slate or authentic muted hardware tones with subtle `#94A3B8`
  to `#CBD5E1` outlines of `1.5` to `2.5` units) so the controller stays legible
  on both dark and light front-end panels.
- **Self-contained:** Plain `<path>`, `<rect>`, `<circle>`, `<ellipse>`,
  `<polygon>`, `<line>`, and `<linearGradient>` elements only. Must rasterize
  cleanly with `resvg` / `librsvg`.

## The layout file (`<emulator>-layout.toml`)

Every control ID MUST match the exact lower-case `name` in `Emulator::buttons`
or `names` in `Console::axes` (`forge-app::standalone::controls`).

```toml
version = 1
emulator = "n64emu"
viewbox = [400, 260]

[[control]]
id = "a"               # exact Button::name or Axis::names[i]
label = "A"            # player-facing short label
group = "face"         # dpad | face | shoulder | trigger | center | left_stick | right_stick | c_buttons
shape = "circle"       # circle | pill | rect | dpad_arm | stick | trigger
x = 0.742              # normalized center X (0.0..1.0 of viewBox width)
y = 0.505              # normalized center Y (0.0..1.0 of viewBox height)
r = 0.036              # radius (for circle/stick) OR w / h for pill/rect/trigger
analog = false         # true for pressure-sensitive buttons or analog triggers

[[stick]]
id = "left"            # stick group name
label = "Analog Stick"
x_axis = ["stick_left", "stick_right"]
y_axis = ["stick_down", "stick_up"]
press = ""             # optional thumb-click button id (e.g. "left_thumb")
x = 0.500              # normalized center X on the controller SVG
y = 0.560              # normalized center Y on the controller SVG
r = 0.068              # normalized outer gate radius
gate = "octagon"       # circle | octagon
```

## How front ends use these assets

1. **Interactive Desktop GUI mode:** Renders the controller SVG large and
   centered. Clicking any hotspot on the controller immediately listens for a
   gamepad button, stick direction, or keyboard key to bind it. Right-clicking
   clears or resets that control.
2. **Gamepad Navigation mode:** Renders navigable spatial button blocks right
   next to the controller sections they map, highlighting the focused control on
   the controller diagram so couch players can configure every button with a
   gamepad alone.
3. **Guided "Map All Buttons" pass:** Walks through every `[[control]]` (and
   each stick direction) in order, highlighting the active target on the
   controller diagram while the player presses the matching button on their
   controller or keyboard.
4. **Live hardware feedback:** Physically held buttons light up directly on the
   controller diagram; analog triggers display live pressure bars and threshold
   markers; analog sticks display live circular/octagonal gauges showing the
   deadzone ring, outer range ring, and live deflection dot.
