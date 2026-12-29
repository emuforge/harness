# Build and verify a frontend interface

Use `emuforge --agent` (backed by `forge_app::agent::AgentHost` and
`forge_app::ui_inspect`) to iterate on, debug, and verify any frontend UI shell,
settings screen, mobile layout, or in-game pause menu without guessing from
written descriptions or relying solely on slow screenshot loops.

## Why this exists

Every emuforge frontend shell (`DECK`, `KART`, `FOLIO`, `FORGE-01`, mobile mode,
and any new contributor shell) draws through `Canvas` and handles input through
`forge_app::shell::View` and `GameMenu`. Running `emuforge --agent` drives the
**real application** headlessly over NDJSON on stdin/stdout:

- **All four input methods:** gamepad (`pad_press`, `pad_hold`, `pad_snapshot`,
  `capture_pad`), keyboard (`key_press`, `type_text`, `find`, `capture_key`,
  `close`), mouse (`click`, `double_click`, `right_click`, `click_ref`, `scroll`,
  `drag`), and touch (`tap`, `tap_ref`, `swipe`, `drag`).
- **Real game launch and in-game pause menu:** selecting a game opens the real
  core headlessly (`step_frames`, `game_input`), opens `InGame` with `guide` or
  `F1`, navigates Save States / Game Saves / Controls / Settings / Report, and
  returns cleanly to the library on Quit.
- **Screen real-estate awareness:** `layout` and `audit_matrix` emit a compact
  ASCII spatial block grid (`#` safe-area insets, `.` unused space, region
  borders, `@eN` tags, `*@eN*` focus), quantitative coverage percentages
  (`chrome_pct`, `content_pct`, `modal_pct`, `osk_pct`, `unused_pct`), and the
  largest empty `dead_zones` across desktop, handheld, and mobile viewports.
- **Gamepad directional coherence:** every press returns a geometric
  `focus_delta` (`dx`, `dy`, `direction_match`: `aligned`, `perpendicular`,
  `reversed`, `wrapped`, `unchanged`, plus `nearby_candidate` when a press is a
  dead end even though a neighbor exists in that direction).
- **Automatic structural lints:** `modal_cutoff`, `osk_collision`,
  `focus_occluded`, `focus_offscreen`, `small_touch_target`, `insets_collision`,
  `hit_overlap`, `text_clipped`, and `low_contrast`.
- **Visual escape hatch (`render_png`):** agents are never walled out of real
  pixels. Call `render_png` with `annotate: false` for raw pixels or
  `annotate: true` to overlay hitboxes, `@eN` tags, focus borders, safe-area
  inset bands, and lint markers directly onto the PNG whenever something looks
  ambiguous or needs visual confirmation.

## Starting a session

Always use a dedicated temporary `--data-dir` (never the person's own data
folder or ROMs unless they explicitly ask):

```sh
T=$(mktemp -d)
XDG_DATA_HOME=$T/data XDG_CONFIG_HOME=$T/config XDG_CACHE_HOME=$T/cache \
  emuforge --data-dir $T/app --roms /path/to/test-roms --agent
```

`--data-dir` moves only the app's own files: the cores still keep their saves, savestates and
settings in the person's own folders, unless the three variables say otherwise. They are for Linux: on
macOS the cores go by `HOME`, so give the app a temporary one. Check
that Settings > Saves is empty before a game is started.

Send one JSON object per line on stdin; read one JSON reply per line on stdout.

### Core commands

| Command | Example | Purpose |
|---|---|---|
| `hello` | `{"cmd":"hello"}` | Protocol version, presets, command list |
| `layout` | `{"cmd":"layout","grid":[80,28]}` | ASCII block grid, real-estate budget, dead zones, focus, lints |
| `snapshot` | `{"cmd":"snapshot","grid":true,"include_text":false}` | Full semantic element tree (`@e1..@eN`), regions, runtime idle state |
| `resize` | `{"cmd":"resize","preset":"mobile-portrait"}` | Switch preset (`desktop-1080p`, `desktop-720p`, `handheld-800p`, `mobile-portrait`, `mobile-landscape`) or explicit `width`/`height`/`scale`/`insets`/`touch`/`dark_mode`/`locale` |
| `set_locale` | `{"cmd":"set_locale","locale":"de"}` | Switch active UI locale hint (`en`, `es`, `de`, `ja`, `zh-TW`, ..., or `null` to reset) |
| `pad_press` / `pad_hold` | `{"cmd":"pad_press","button":"right"}` | Gamepad nav (`up/down/left/right/south/east/west/north/l1/r1/l2/r2/start/select/guide`) with `focus_delta` |
| `key_press` / `type_text` | `{"cmd":"key_press","key":"/"}` | Physical keyboard nav, shortcuts, typing mode, key capture |
| `click` / `click_ref` | `{"cmd":"click_ref","ref":"@e9"}` | Real coordinate mouse click (resolving `@e9`'s center so hit-testing and occlusion are still exercised) |
| `tap` / `tap_ref` / `swipe` | `{"cmd":"swipe","from":[195,600],"to":[195,260]}` | Real touch slop, vertical/horizontal axis lock, elastic scroll |
| `audit_nav` | `{"cmd":"audit_nav","probe_directions":true}` | 4-way directional focus probe, mouse-only controls, reachability |
| `audit_matrix` | `{"cmd":"audit_matrix"}` | Multi-viewport real-estate and lint table across desktop, handheld, and mobile |
| `game_input` / `step_frames` | `{"cmd":"step_frames","frames":10}` | Drive a launched core headlessly and verify `frame_hash` advances |
| `render_png` | `{"cmd":"render_png","path":"/tmp/out.png","annotate":true}` | Dump raw or debug-annotated PNG of frontend, running game, or composited in-game menu |
| `batch` | `{"cmd":"batch","commands":[...]}` | Run a multi-step journey in one round-trip |

## Turning a mockup into a real frontend shell

Follow this loop when building a new UI scheme or refining an existing one:

1. **Instrument regions and hits as you build:**
   - Draw through `Canvas` (`src/draw.rs`) and emit `canvas.push_region(...)` for
     any new container, modal, rail, or keyboard strip.
   - Push interactive targets through `hits` and ensure `src/inspect.rs` maps
     any new `Hit` variant with an accurate `label`, `role`, `focused`,
     `selected`, and `pad_focusable` flag.
2. **Audit screen real estate across viewports (Dark and Light):**
   - Run `audit_matrix` (with `include_grids: true` when exploring) across
     `desktop-1080p`, `desktop-720p`, `handheld-800p`, `mobile-portrait`, and
     `mobile-landscape`.
   - Test both polarities by sending `{"cmd":"resize","dark_mode":true}` and
     `{"cmd":"resize","dark_mode":false}` after each preset resize (with
     `theme.mode` left unset / Auto OS), and confirm `state.extra.theme_mode`
     reports `"dark"` / `"light"` with 0 `low_contrast` lints.
   - Reuse the universal shell primitives in `src/shells/mod.rs`, `src/style.rs`,
     and `src/home.rs` (`draw_art_or_no_art`, `draw_contained_cover`,
     `draw_compat_seal`, `draw_prompt_footer`, `has_active_scrape`,
     `push_clipped_hit`, `style::ok_ink`, `FocusZone::Sidebar`,
     `Hit::ToggleSidebar`, and `Home::handle_common_pad_shortcut`) so new themes
     share layout, clipping, contrast, and gamepad shortcut behavior with minimal
     per-shell boilerplate.
   - Inspect `dead_zones`, `unused_pct`, `clipped_elements`, `modal_cutoff`,
     `insets_collision`, and `small_touch_target`. Adapt column counts, panel
     splits, and compact chrome until every viewport uses its real estate
     cleanly.
3. **Verify gamepad directional navigation on every screen:**
   - Run `audit_nav` (`probe_directions: true`) and step through Library,
     Search + OSK, Details, Start menu, every Settings category, and every
     In-Game Menu page.
   - Fix any `direction_match: "reversed"` or `direction_match: "unchanged"`
     with a `nearby_candidate` (dead end), any focus trap where `east`/Escape
     fails to back out, and any `mouse_only_controls` that lack a gamepad path.
4. **Verify all four input methods and the real game loop:**
   - Exercise gamepad, keyboard (`/` search + `type_text`), mouse (`click_ref`,
     `right_click`, `scroll`), and touch (`tap_ref`, `swipe` in portrait and
     landscape mobile presets).
   - Launch a game, verify `step_frames` advances with `game_input`, open the
     in-game pause menu (`pad_press` `"guide"` or `key_press` `"F1"`), test
     menu navigation, and confirm Quit returns cleanly to `"frontend"`.
5. **Confirm pixels when needed and add a regression test:**
   - Whenever a layout looks subtle or ambiguous, call `render_png` (both plain
     and `annotate: true`) and inspect the image. Delete temporary PNGs when
     done.
   - Add or extend a deterministic `AgentHost` test in `repos/frontend/src/inspect.rs`
     covering the new shell or flow so `cargo test` guards it permanently.
   - **Verify internationalization ([guides/i18n.md](../i18n.md)):** route all new
     user-facing copy through `crate::i18n::t` / `tf`, update all 16 locale files
     in `repos/frontend/assets/i18n/*.json`, regenerate the CJK subset font if new
     CJK/Korean characters were added (`python3 tools/subset_cjk.py`), and verify
     zero clipping/overlap lints with `set_locale` in a long-string locale (`de`)
     and a CJK locale (`ja` or `zh-TW`).
6. **Keep performance lean (both GPU and software rendering):**
   - Follow the permanent performance invariants in `repos/frontend/AGENTS.md`
     and `repos/forge/AGENTS.md`: O(1) cached library views (never scan
     `Home.groups` per frame), zero disk I/O or eager SVG rasterization inside
     `draw()`, gate `radial_glow`/`shadow`/`focus_glow`/blur behind
     `canvas.is_gpu()`, reserve zoom/lift/ring padding inside scroll clips, and
     confirm `runtime.idle == true` with `next_wake_ms == null` once animations
     settle.
