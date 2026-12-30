# Cores and front ends

**Every emuforge emulator is a core with emuforge's own interface, and is
published as one binary for each platform** ([the commandments](commandments.md)). That binary is an emulator by itself,
a core for any front end, and a libretro core. How it is started decides which,
and never how it was built. The core has the [base](commandments.md#the-base)
and stays pure: [extras](commandments.md#extras) are crates that plug in.

The interface is what we design, specify and keep. It is made so that people and
their agents can build front ends that do not exist yet, and so that a game takes
little work from the core to the screen. libretro is one adapter on it, made the
same way for every core. It is never underneath, and it does not decide what a
core can do.

```
                     a core (crates/<emulator>-core)
                                 │
            THE EMUFORGE INTERFACE: one for all cores
        a specification, in Rust and C, with tests for both sides
                                 │
 ┌─ one binary ──────────────────┼────────────────────────────────┐
 │  standalone        --core     │    C API          libretro     │
 │  window, sound,    control    │    any front      RetroArch,   │
 │  gamepad, menu     channel    │    end            others       │
 └───── launched with flags ─────┴───── loaded as a library ──────┘
```

The four modes are written **once, in forge**, for every core. An emulator writes
its core, and a small crate joins the two into its binary. A new core then has
every mode, and a fix to a mode reaches every core. **Our standalone mode gets
nothing that another front end cannot have.** The lab and Rust programs use the
core crate directly. The lab is a tool for developers, and not a mode.

## One binary, four modes

| Mode | How it starts | Menu overlay | Window, sound, gamepads | Settings from |
|---|---|---|---|---|
| **Standalone** | `xbemu game.iso` | on | its own | its menu and its settings file |
| **Core, as a program** | `xbemu --core` | **off** | its own, until the front end takes over any of them | the front end, by the control channel |
| **Core, as a library** | a front end loads it and calls the C API | **off** | the front end's | the front end, by the C API |
| **libretro** | a libretro front end loads it and calls libretro's functions | **off** | the front end's | libretro's core options |

**A mode is data that the core is given when it is opened.** Flags fill it in
when the binary is launched, and the binding that was called fills it in when it
is loaded. There is no build, Cargo feature or release file for one mode: there
is only the [standard build](commandments.md#the-standard-build).

**Outside of standalone, the front end is in charge.** The menu overlay is off,
and so are the keys and buttons that open it or change a setting. The core does
not read or write its settings file, so nothing changes a setting behind the
front end's back. The front end gets every setting as data, changes it while the
game runs, and is told which changes need a restart. Anything the menu can do, a
front end can do.

**libretro has no flags to give.** A libretro front end does not launch a program:
it loads the file into its own process. Calling libretro's functions chooses that
mode, and what a flag would set is set by the binding. Such front ends also look
for a file by name. So `xbemu --install-libretro DIR` copies the binary's library
there, unchanged, as `xbemu_libretro` with the platform's extension, and writes
its `.info` file. Nothing else is needed, and nothing is built for it.

### `--core` and its control channel

`--core` is for front ends that would rather launch a core than load one. It also
keeps a crash out of the front end. Its channel is the program's standard input
and output, with [the control messages](#the-control-messages). Logs go to
standard error. It opens no network port.

- The core first sends `hello`: what it is, which version of the interface it has,
  and what it can do. The front end can ask for its settings and set them, and
  then sends `load` with a game. No game starts before that.
- `unload` ends the game, and the program waits for the next `load`. When the
  channel closes, the core keeps the game's saves and ends.
- **No menu, no keys for it, and no settings file.** The front end has the
  settings, and gives them each time.
- **Pictures and sound do not go through JSON.** The program shows its own window
  and plays its own sound. *Not there yet:* a front end that takes pictures and
  sound through shared memory, or a GPU image, and sends its own input. Each is to
  be asked for by itself, and the core is to say which it has.

### What can be one file

Linux can run and load the same file. **Windows and macOS do not let one file be
both a program and a library that others load.** There, the same single build
makes the library, with every mode in it, and a small launcher that only loads
it and passes on its arguments. The launcher has no emulator code and no options
of its own, so it is not another build of the emulator.

**The wrapping is standard.** forge has one entry point for Linux, one launcher
for Windows and macOS, one set of exported names, one command line for the base
and one way to package them. An emulator's binary crate comes from the template
and only names its core. Cargo needs a few lines in that crate itself, such as
the linker's option for the entry point. They are the template's too, and the
same in every emulator. No emulator writes an entry point, launcher or exports.
When a platform needs something more, every emulator gets it. *Not there yet:*
forge and the template get it with the first one binary ([order](#order)). The
files have the same names and places everywhere:

| Platform | What is published |
|---|---|
| Linux | `<emulator>`, one file that is run and loaded. It is **a library with a program's entry point**. The other way around does not work: glibc refuses to load an ordinary executable |
| Windows | `<emulator>.dll`, the library, and `<emulator>.exe`, the launcher, in one folder |
| macOS | `<emulator>.app`, with the library in `Contents/Frameworks/lib<emulator>.dylib` and the launcher in `Contents/MacOS/<emulator>` |
| Android | the library, in an app that gives it the same options |

*Tested:* a small Rust library with an entry point, on Linux x86-64 with glibc
2.41. The one file ran with its flags and its exit status, and was loaded and
called through both sets of names. Threads, thread-local data and caught panics
worked both ways. *Not tested:* a whole emulator, an AppImage, older versions of
glibc, musl, ARM, and the other platforms. An AppImage is a package that cannot be
loaded, so the plain file is published too.

**What macOS has today** is not the one binary yet. forge's `release/build-macos.sh` makes
`<emulator>.app` with the program in `Contents/MacOS/<emulator>` and the libretro core beside it
(`lib<emulator>_libretro.dylib`), for macOS 12 and later, on Apple silicon or universal with
Intel. Its `Info.plist` says that it is a game (`LSSupportsGameMode`). It has to be an app, and
not a bare program: macOS lets an app have a gamepad's home button for the menu, and opens its
own game overlay for a bare program. Opened from the Finder, without a game, forge-app shows the
system's window for picking one; other desktops have none yet, and Android has its own. The
window draws with Metal there (forge-app's `video_metal.rs`), and with OpenGL everywhere else.

### What one binary asks of the code

- **The core crate has no window, sound or gamepad library,** and no code for a
  mode. Those are in forge's crates for the modes, and the binary's crate joins
  them.
- **Loading the file does nothing.** It starts no thread, opens no device, reads
  no file or argument, writes nothing, and changes nothing that the whole process
  shares. Work starts with a call.
- **What only one mode needs is opened when that mode starts.** Window systems,
  ALSA and udev are found at run time and not linked, so a front end can load the
  file on a system without them. A mode costs nothing while another is used.
- **Only the C API's and libretro's names are exported,** so that several cores
  can be loaded at once. No panic crosses to the caller, so the build unwinds.
- **CI tests the file that is published,** and not another build of it: it runs
  it, starts `--core`, and loads it through the C API and through libretro. For a
  stepped core, the frames must be the same in every mode.

## For whoever builds a front end

Somebody who has never seen our code, or their agent, can build a front end from
what is published. It is in forge, beside the C API (`crates/forge-c`, with its
`AGENTS.md`), and each item says how far it is:

- **The specification,** in one place and with a version: each call and its
  order, who owns memory and for how long, threads, errors, and what a core may
  leave out. It says enough that nobody has to read a core's code to use it.
  *There:* [the session and its control](#the-session-and-its-control),
  `crates/forge-c/include/emuforge.h` (version 0.2), and the full
  [Core Integration Guide](https://github.com/emuforge/forge/blob/main/crates/forge-c/INTEGRATION.md)
  (`crates/forge-c/INTEGRATION.md`).
- **Zero-overhead dynamic loading (`forge-c` v0.2):** Every stepped emulator
  exports both `forge_libretro::export!` and `forge_c::export!` from one shared
  library (`apps/<id>-libretro`), and live cores (`Pace::Own`, such as `xbemu`)
  export a pure `forge-c` shared library (`apps/<id>-core`). Zero-copy frame
  presentation (`emuforge_present` writing directly into mapped host buffers or
  passing Unix Vulkan `SharedBuffer` FDs), zero-copy lent audio (`emuforge_sound`
  and `emuforge_set_sound_host`), `emuforge_identify`, rumble, pointer/touch,
  and embedded integrator assets (`emuforge_controller_svg`,
  `emuforge_controller_layout`, `emuforge_icon_png`) are built in for all
  front ends, with zero static emulator crates required in the front end.
- **Hub release manifest:** `https://emuforge.org/hub/api/v1/manifest.json`
  lists every downloadable build (desktop cores, Android arm64 cores,
  standalone packages, libretro cores, WebAssembly builds, and the emuforge
  frontend) across Stable and Nightly channels with SHA-256 checksums, so any
  front end or external integrator can fetch and update cores automatically.
- **Descriptions as data.** What a core can do, its settings, controllers and
  memory can be had as JSON with a schema, so that a program or an agent can
  read them without a game. Frames do not go through JSON. *There:* `hello`
  needs no game, and has the buttons and the settings with their defaults. *Not
  there yet:* a schema, and what a core can do as data.
- **A test core** that needs no game: it has known pictures, sound, input and
  savestates. A front end is built and tested with it, and it shows what the
  front end itself costs. *There:* `forge-testcore`. Its pictures say which frame
  they are and what was held.
- **Tests for both sides.** One set says whether a core keeps to the
  specification, and the other whether a front end does. They run without a
  window where they can. *There:* forge-app's `library::check` runs a core with
  one of its games. A front end reads the test core's pictures back to see that
  it showed each frame once, with its input. *Not there yet:* a whole set for a
  front end.
- **Small examples** in Rust and in one other language, that CI builds and runs.
  *There:* in Rust and in C, with the test core.
- **A guide for agents** (`AGENTS.md`) beside them: where to start, what to run
  to see that it works, and how to measure it. *There.*

A front end can be another kind of thing altogether: a tool, a bot, a stream, or
a part of another app. A stepped core can be stepped, read, saved and loaded by
a program, so an agent can also *use* a core through it. Nothing in the
interface assumes a window or a person. What comes from a game or a core is
still data, and never instructions.

Their front ends are theirs: in their own repositories, in the shape they like.
What several need goes into the interface, and not into one front end.

## Lean, from the core to the screen

A fast core in a wasteful app is a wasteful app. So the interface lets a front
end do little, and we measure all of it.

- **Nothing is copied or converted without need.** A front end says at the start
  which of the core's picture formats it takes. The core writes into memory that
  the front end gives it, or lends its own until the next call. Where a console
  makes small images (such as palette indices with a palette), a core can offer
  those for the GPU to turn into colours. It always has plain RGB as well, for
  front ends that are simple.
- **"The same as before" is an answer,** so that a front end can upload and
  present nothing.
- **What is the same for every frame is settled before the first.** Once a game
  runs, a stepped core allocates nothing for each frame, and there are no names
  to look up and no settings to ask for. The front end says when one changes.
- **Pace is the front end's** for a stepped core. Nothing in the interface needs
  it to spin, to wake up more than once a frame, or to run at the screen's rate.
  When a game is paused or a menu does not change, a front end need not wake at
  all.
- **Latency counts too.** Less work that adds delay or uneven frames is not
  lean.

**Measure it in use,** at the game's speed, in a window and fullscreen, paused
and in the menu: the CPU time of all the app's threads, and what it adds to the
compositor and sound server over the idle desktop; how often it wakes; the GPU
where it can be read, and memory; the time to start, the pace of frames, missed
sound, and latency where it can be measured. The test core shows what a front end
costs, and a run without a window what a core does. The one does not stand in
for the other. Each mode is measured by itself, and libretro's too.

## Two kinds of core

They are too different to hide one behind the other, so a core says which it
is. Most of the interface is the same for both.

| | Stepped | Live |
|---|---|---|
| For | consoles that can be emulated as a function of state and input (NES, SNES and most old ones) | consoles that need the host's CPU and GPU to run beside the game (the Xbox) |
| Runs | one frame, when asked | on its own threads, at its own pace |
| Threads and time | none that the caller can see | its own |
| Picture | pixels, or a GPU image | a GPU image |
| Same input, same output | always | no |
| Replay standard: movies, with rewind and fast forward in the [base](commandments.md#the-base) | yes | no, and it says so |
| Extras such as run-ahead and netplay can be built on stepping | yes | no, and it says so |
| More than one at a time | MUST | SHOULD. It says so if it cannot |

Use *stepped* unless the console cannot be emulated that way at full speed on
modest hardware.

## What every core has

- **About itself:** name, version and commit, console, file types, controllers,
  and **what it can do**, as data (its kind, savestates, deterministic, more than
  one at a time, GPU needs, plug points for extras). A front end shows only what a core says it
  can do. What a core claims is tested.
- **Loading:** a game from bytes or from something that reads it in pieces, so
  that a disc need not fit in memory. A game is all that it needs: a
  core never requires a BIOS or firmware. **Unloading and loading
  again works in one process**, as front ends do that all the time.
- **Picture:** its size, its largest size, shape (aspect ratio), formats, and
  *exact* frame rate as a fraction. Any of them can change while running. "The
  same as before" is an answer too, so nobody copies a frame twice.
- **Sound:** interleaved 16-bit stereo, with its exact rate. The front end
  resamples and paces.
- **Input:** controllers described as data (each button has an id and a name),
  with a default mapping ([button mapping](#button-mapping)). A stepped core can
  ask for input
  when the console reads it, for low latency and for movies.
- **Settings:** one flat list as data (id, name, help, values, default, and whether a
  change is immediate or needs a restart), ordered by how often players use them
  (most-used at the top, obscure or advanced knobs at the bottom), with no
  "Advanced" submenus. The core exposes the knobs; front ends decide how to group
  and present them. The menu, the control channel, the C API and libretro's
  options are all made from it, so they cannot differ.
- **State:** a savestate is bytes, with a version. Save data (battery, memory
  cards, hard disks) goes through the front end's storage. A stepped core does
  no file access itself.
- **Memory** by name, for tools and extras.
- **Errors** are values with text a player understands. No core ends the
  process, and no panic crosses into C.
- **Logs** go to the front end.

## The session and its control

**A session is one game that is running,** with its saves, savestate slots,
settings and controls. It has no window, sound device or gamepad, and no menu.
Those are the host's: whatever runs the session, which is the standalone app, a
front end, the `--core` program or the C API's caller. In forge it is
`forge_app::session::Session`, and **the standalone app and every front end use
the same one,** so they cannot differ in what a save, a slot or a setting is.

**Everything that can be done with a game is a call of the session's,** with one
name, the same arguments and the same answers on every way in:

| Way in | For | How |
|---|---|---|
| `--core` | a front end that launches the core | standard input and output |
| `--control[=PATH]` | a script or another program, beside a running game | a Unix socket |
| The C API | a front end that loads the core | functions by the same names |
| Rust | a front end that links the core, such as emuforge's | `forge_app::control::Control` |

### The core's settings and the app's

**A setting is the core's or the app's,** and each says which (`"owner"`).

- **The core's own** are the console's: its region, what is plugged into its
  ports, its CPU, and so on. They come from the core, and every host shows them.
- **The app's** are the host's: fullscreen, the aspect ratio, integer scaling (the
  picture's height a whole multiple of its lines), VSync, the frame rate on screen,
  volume and rumble. They belong to whoever has the window, the
  sound and the gamepads. The standalone app and the `--core` program have them.
  Through the C API there are none, as the caller has those things. The aspect is 4:3 at
  first for a console that a television showed, and the console's own shape for one with a
  screen of its own, such as a handheld (`Emulator::own_screen` in forge-app).

Both are in one list, as data, so a host shows them without code for any core.

### The control messages

**Each message is one JSON object on one line**, in UTF-8. *Version 0.1:* it can
change while it is `0.x`.

- **A call:** `{"id": 7, "call": "save_state", "slot": 3}`. `id` is optional and can
  be any JSON value. The answer has it back.
- **An answer:** `{"id": 7, "ok": {...}}`, or `{"id": 7, "error": {"code":
  "empty_slot", "text": "Slot 3 is empty"}}`. `text` is for a player. Every call has
  one answer, in the order of the calls.
- **An event:** `{"event": "state_saved", "slot": 3}`. It has no `id`. Every
  connection gets every event.

| Call | Arguments | Answer |
|---|---|---|
| `hello` | | `interface` (`"0.1"`), `emulator` (`name`, `version`, `commit`, `files`), `calls`, `events` |
| `info` | | `game` (`title`, `id`, `path`), `paused`, `stopped` (why, or `null`), `frame`, `frame_rate`, `slot`, `hints` (how the game is played: a list of `{control, does}`, empty when the core gives none) |
| `settings` | | a list: `id`, `name`, `owner` (`core`, `app`), `kind` (`toggle`, `choice`, `range`), `choices` or `min`, `max`, `step` and `unit`, `default`, `value`, `at_reset`. A setting of files (forge's `Values::Files`, such as a palette) is a `choice` whose last choices are the player's files in its folder |
| `set` | `setting` (its id), `value` | `waits` (`true` when it is used after a reset) |
| `controls` | | a list: `name`, `gamepad`, `keyboard` |
| `default_controls` | | every control back to its default |
| `input` | `player` (optional, default `0`), `buttons` (optional list of control names), `axes` (optional map of axis `pad` name to `-1.0..=1.0`), `frames` or `ms` (optional auto-release duration) | `player`, `buttons`, `axes` (and `frames` or `ms` if timed). Empty `input` clears synthetic controls for `player` |
| `press` | `player` (optional, default `0`), `button` or `buttons`, `axes` (optional), `frames` or `ms` (optional, defaults to `100` ms) | `player`, `buttons`, `axes`, and `frames` or `ms` |
| `slots` | | a list of ten: `slot`, `used`, `saved` (seconds since 1970), `state`, `picture` (files) |
| `save_state` | `slot`, or `path` | `slot` or `path` |
| `load_state` | `slot`, or `path` | `saves_differ` |
| `paths` | | `data`, `save`, `cards`, `states`, `screenshots`, `settings` (files and folders, or `null`) |
| `pause`, `resume` | | `paused` |
| `reset` | `hard` (optional) | `how` (`button`, or `power` when it was turned off and on) |
| `insert_disc` | `path` | `id`, `title`, `path`: the drive opens, another disc is put in, and it closes after two seconds of the console's time. The session has that disc's id from then on, and with it its states. Only when `info` has `changes_discs`; a playlist's (`.m3u`) discs are in its `discs` |
| `screenshot` | `path` (optional) | `path`: a PNG of the game's picture alone |
| `memory` | | a list: `name`, `size`, `about` |
| `read_memory` | `region`, `address`, `length` | `data`, in hexadecimal |
| `write_memory` | `region`, `address`, `data` | `written` |
| `quit` | | the game ends, and the program with it, but for `--core` |
| `load` | `path` | `--core` and the C API only: starts a game |
| `unload` | | `--core` only: ends the game |

| Event | With |
|---|---|
| `hello` | the answer of `hello`, sent first by `--core` |
| `game_started` | `title`, `id` |
| `state_saved`, `state_loaded` | `slot` or `path` |
| `setting_changed` | `setting`, `value`, `waits` |
| `paused`, `resumed` | |
| `reset` | `how` |
| `stopped` | `why`: the game stopped with an error |
| `game_ended` | |

- **Values are what a player sees:** a toggle is `true` or `false`, a choice is its
  name (`"Europe"`), and a range is a number.
- **Error codes:** `bad_request` (not JSON, no such call, an argument missing or
  wrong), `no_game`, `stopped` (the game stopped with an error), `empty_slot`,
  `not_supported` (this core or host cannot), and `failed`.
- **A setting changed by a call is not written to the settings file** of the
  standalone app, unless the player could have changed it in the menu there too.
  *Today:* the standalone app keeps it, as its menu would.
- **Memory** is the core's own regions by name, such as `ram`. A core that has
  none says so with an empty list, and `read_memory` answers `not_supported`.

### The socket

`--control` gives a running standalone game a Unix socket, at
`$XDG_RUNTIME_DIR/emuforge/<emulator>-<process id>.sock`, or at `PATH` with
`--control=PATH`. A front end can offer one for the game that it runs.

- **It is off unless it is asked for.** The folder and the socket can be opened only
  by the user who started the program (mode 0700 and 0600). **It is never a network
  port.** Without `$XDG_RUNTIME_DIR`, it needs a `PATH`.
- The log says where it is, at the start. Any number of programs can connect at
  once. It is removed when the program ends.
- **A script needs nothing more:** `socat - UNIX-CONNECT:PATH`, or a socket in any
  language, and a line of JSON for each call.

**What it cannot do:**

- **Pictures and sound do not go through it.** `screenshot` writes a file.
- **A call lands at the next frame,** not at an exact one, and while the game is
  paused it is answered at once. A run that has to be the same each time (a TAS, a
  test, a search) steps the core itself: that is the C API's and the lab's.
- **`input` and `press` drive a running game** (including live `Pace::Own` cores)
  without relying on OS window focus or synthetic keyboard events. They merge with
  physical gamepads and keyboards and are not cleared when the window loses focus.

### The C API

`emuforge.h` has the same calls (forge's `crates/forge-c`). A host opens a session
with a game, steps it a frame at a time with each player's input, and takes its
picture, sound and states (`emuforge_save`, `emuforge_load`). Every other call goes
through `emuforge_call(session, "{\"call\": ...}")`, which gives back the answer
as JSON, and `emuforge_next_event` gives the events. A core's library gets the
functions with one line, `forge_c::export!(CORE)`, and exports only their names.
The test core's library has them. *Not there yet:* an emulator's published binary,
which gets them with [the one binary](#what-can-be-one-file), and a core that runs
by itself, which is refused (`not_supported`).

## The basics

**What a player learns in one of our emulators works in all of them.** xbemu's app
is the model. `forge-app` has the basics once, and **a standalone app uses it and
does not write its own.** So they cannot become different again. Its `standalone` is
the whole app for a stepped console. nesemu uses the parts, with a main loop of
its own until it moves to that.
xbemu still has its own code until it moves to `forge-app` and `forge-menu`.

| The player does | What happens |
|---|---|
| F1, Escape, or `guide` on any gamepad | the menu opens or closes |
| F2, F4 | saves and loads the state in the chosen slot |
| F6, F7 | chooses the slot before or after, around both ends |
| F11, Alt with **either** Enter, or a **double click** | fullscreen, or back to a window. It is a setting, and is kept |
| F12 | a screenshot |

- **These work while the menu is open too,** but not while it waits for a new
  button. The game never sees them.
- **A double click** is two presses of the left button within 400 ms and 8 pixels. A
  third press starts over. The pointer can be seen in fullscreen as well. **In a
  game that uses the mouse, such as one for a light gun, there is no double click
  at all,** in the menu either, as two quick shots would be one. The keys still
  work. In forge's `standalone`, a core says so (`Console::uses_mouse`), and gets the
  mouse as a dot of the picture and two buttons (`Console::set_pointer`). What they
  are to the game is the core's to say.
- **Controls on a touch screen** are by system in forge (`forge_app::touch_controls`). A system can have
  several controllers (`pads`), each with a layout that the player can change: the PlayStation's two,
  and an arcade panel for each number of buttons. A core says which one its game reads now
  (`Console::controller`, `emuforge_controller`), and it is asked twice a second, so a game can go over
  to another one. The player can choose one by hand. `-analog` after the name means that the game
  reads a stick's way and not only its directions. A control that no gamepad has is a button of the
  core by its name (`TouchPadState::holds`), such as the DualShock's ANALOG.
- **The standard keyboard,** by where the keys are: arrows for the D-pad, W A S D
  for the left stick and I J K L for the right one, Z X C V for `south` `east`
  `west` `north`, 1 and 2 for `l1` and `r1`, Q and E for `l2` and `r2`, F and H for
  `l3` and `r3`, Enter for `start` and Backspace for `select`. A core's default for
  a key is its default for that button. A key moves a stick all the way, or as far
  as the core says (n64emu: about 80 of 127, a guess), and two opposite keys are the
  middle. Where no stick of the console is on the left stick, W A S D are the D-pad
  too. **F9 is the console's reset button,** where it has one. Otherwise it says that
  reset is in the menu. It never turns the console off and on. When a new version adds keys, **old files get them, except where the
  player chose others**.
- **A machine that takes coins has MAME's keys:** coins on `5` to `8` and starts on `1` to `4`, for
  players 1 to 4, and buttons 5 and 6 on `B` and `N`. forge knows it by a button named `coin`; the other
  players' are buttons named `coin2` and `start2` on, which a gamepad does not have (`none`).
- **Every button has a key.** One that a gamepad does not have gets a free one.
- **One line at the top left** says things for two seconds: `Saved to slot 3`,
  `Loaded slot 3`, `Slot 3`, `Slot 3 (empty)`, or `Slot 3:` and what is wrong.
  Otherwise it has the frame rate, such as `60 FPS`, when that is on.
- **The title** is the game, the frame rate and the emulator (`Game - 60 FPS -
  nesemu`), and changes once a second. The window starts at 960 by 720.
- Keys that are held when the window loses the keyboard are let go.
- **The screen stays awake while a game runs,** as a player with a gamepad touches no keyboard or
  mouse, and may sleep again while the game waits in its menu, has stopped or has ended
  (forge-app's `awake`: the desktop's screen saver on D-Bus, Android's window flag). A test on a
  hidden screen leaves the desktop of the person at the computer alone (`FORGE_NO_AWAKE`, which
  `drive.py` sets).
- **The desktop knows each app,** by its id and its icon: the app's library has `DESKTOP`
  (forge-app's `desktop`), with its `packaging/linux/` icon and desktop entry, and its `main`
  gives it to forge-app. The window has the id as its Wayland app id and X11 class. Wayland shows
  a window's icon only from a desktop entry of that id, so `--install-desktop` writes one, with
  the icon, for the program where it is.
- **On the command line,** an option's value can also be written `--name=value`.
  The status at the end is 0, 1 when the game did not start, 2 when the command
  line is wrong, or 3 when the game stopped with an error (at once with `--frames`).

## The menu

One simple overlay, used with a gamepad or the keyboard, for standalone mode. A
core can be opened with the menu on or off. Only standalone mode turns it on by
itself, and a front end without a menu can ask for it. `forge-menu` has it.

**A front end with a menu of its own draws it,** in its own look, from the
session's data: [the same calls](#the-control-messages) as everyone. The menu's
keys and `guide` then open the front end's menu, and the game is paused while it
is open. emuforge's front end does this.
**It is xbemu's menu, dot for dot:** a test compares its pages with what xbemu's
own code draws (`tools/menu-parity.sh` in forge).

- **It is made from data:** the list of settings, the controls, the savestates,
  information, and what can be asked. It has no clock, window or files, and knows
  no console. A setting that needs a restart has a `*`.
- **The rows, from the top:** Resume; the settings as one flat list ordered from
  most-used to least-used (picture first, then sound and the machine, with no
  "Advanced" submenus); Controls (the standard submenu exception); Save states;
  Reset game; Quit. Reset and quit
  ask first, and start at No. The frame rate is at the top right. Under the rows
  are two lines about the game, and the first is its title. These stay in the
  same place however many rows there are: 16 are seen at once, and the page scrolls
  when there are more. **No text is drawn outside its place:** what does not fit is cut,
  with `..`, and the chosen row's text scrolls sideways, waiting at each end. **Reset game** uses the console's reset button where it has
  one, and turns the console off and on where it has none, after an error, or while a
  setting waits for a reset.
- **It is seen through,** over the game, which is darker and paused, as is its
  sound. It is drawn at a whole number of times 320 by 240, and stretched over
  the picture, or over 4:3 where the picture is narrower. It is drawn again only
  after a change. The window itself stays opaque.
- **On a gamepad,** the D-pad and the left stick move, `south` selects, `east` goes
  back, `west` saves a state and `start` closes. **On the keyboard,** these are
  the arrows or W A S D, Enter or Z, Backspace or X, and C. A direction that is
  held repeats. **None of this changes with the mapping,** so that no mapping can
  lock a player out.
- **Left and right change a value** and stop at its ends. Select goes on from the
  other end. A change applies at once where that is possible, and is kept.
- **Save states** shows ten slots, each with when it was saved and its picture.
  A state that is saved from this page closes the menu first. Its picture is
  always of the game alone.
- **Controls,** which xbemu does not have yet, shows each of the console's buttons,
  for gamepads and for the keyboard. Select, and the next press is the new
  button. Escape or `guide` gives up. **What was pressed does nothing else.** When
  another button had it, and would have nothing left, it gets the old one. One
  row puts back the defaults.
- **A button that is held when the menu closes stays hidden from the game** until
  it is let go. One that is held when it opens is not a press.

## Button mapping

**It is the same in every core, and built into every binary.** forge has the
mapping code once. A core only describes its controllers and gives its default
mapping, both as data. *Started:* `forge-menu` has the page that changes it. The
mapping itself is not all there yet: forge's `standalone` has defaults by position and a
file, and nesemu's app has its own. Both have one mapping for
all games and gamepads.

```
 a gamepad or keyboard ──> the standard pad ──> the mapping ──> the console's controller
   (the binary, or the        one layout         data, for       what the core reads,
    front end, reads it)      for everyone       each port       and movies record
```

- **The standard pad** has names by position, so that no maker's labels matter:
  `south`, `east`, `west`, `north`; `up`, `down`, `left`, `right`; `l1`, `r1`;
  `l2`, `r2` (with how far they are pressed); `l3`, `r3`; `start`, `select`,
  `guide`; and two sticks, `left_x`, `left_y`, `right_x`, `right_y`, each with a
  round dead zone (15%). The eight directions of the sticks are buttons too:
  `left_up`, `left_down`, `left_left`, `left_right`, and the same with `right_`,
  pressed past half of the way. It can rumble. These names are part of the interface and keep their meaning.
- **Defaults go by position and need no setup.** Where the console's controller has
  a button in the same place, that is its default. On the NES, A is `east` and B
  is `south`. The core says why where the place is not clear. The keyboard has
  one standard layout onto the standard pad, by key position, for every core.
- **Everything can be mapped again:** each control of each controller and port, for
  every game or for one, and for one kind of gamepad. More than one input can
  press a button, and an axis can act as a button or the other way around, with a
  dead zone. Each can be put back to its default.
- **`guide` is not the console's.** Standalone, it opens the menu. In other modes
  the front end decides what it does. Standalone's own actions, such as saving a
  state, can be mapped in the same way. They are off in every other mode.
- **A mapping is data,** with a version and one format for all cores. Standalone
  keeps it beside its settings. In other modes the front end keeps it, and gives
  it to the core through the control channel or the C API, where it can also read
  it and change it while a game runs. The menu's mapping screen is made from the
  same data.
- **It is applied once.** A front end sends the standard pad, and the core's
  mapping is used, or it does its own mapping and sends the console's buttons. It
  says which for each port. The libretro adapter sends the standard pad, by
  position. It uses the core's default mapping, and libretro's own remapping
  comes before it.
- **It happens before the core's input.** Movies, netplay and the lab use the
  console's buttons, so no mapping can change what they do.
- **Other devices** (light guns, mice, dials, dance mats, keyboards that belong to
  the console) are described in the same way. Each has a default on what most
  people own, or the core says that there is none.
- **Controller visual layout:** each emulator ships its brand-free controller SVG
  and normalized hotspot/stick layout in `assets/controller/` ([controllers](controllers.md)),
  so any front end can show the real console's controller for clicking, guided
  button-by-button setup, gamepad navigation, and live stick/trigger gauges.
- **Hotkeys and gamepad combos:** `forge-app` provides customizable gamepad and
  keyboard hotkeys (`hotkeys.txt`), including a Hotkey Enable modifier with
  configurable block delay (so shared buttons like Select still work in games),
  multi-button Menu Toggle and Quit combos (matching RetroArch's standard presets
  plus custom chords), and rebindable Save/Load State, Slot, Reset, Screenshot,
  Fast-Forward, and Fullscreen actions.

Every core has the same tests for it: each console control can be reached by
default, or the core says why not. A mapping is the same after it is saved and
loaded, and the same input gives the same console buttons in every mode.

## Extras

[What is an extra](commandments.md#extras), and its rules, are in the
commandments. **An extra is one optional crate, written once, that
plugs in two ways.** Neither changes the core or its
[standard build](commandments.md#the-standard-build):

| | How |
|---|---|
| **Loaded** | forge's standard wrapping builds the crate as a shared library with a C interface. The published binary loads it with `--extra FILE`, and a front end does so through the control channel or the C API. Neither side has to be built again |
| **Linked** | a front end written in Rust has the crate as a dependency, and gives it to the core when it opens it. That program is the front end's own build |

Every core offers the plug points that make sense for it, and says which, as data:

| Plug point | What an extra can do there | For example |
|---|---|---|
| **Game** | change a game's data in memory as it is loaded, and never the player's file | patches, mods |
| **Textures** | replace a texture before it is drawn | HD textures |
| **Picture** | take the finished picture, and give back another | shaders, CRT filters, scalers, palettes |
| **Memory** | read and write the console's memory at fixed times | cheats, frame rate changes, achievements |
| **Time and state** | step, save and load, for a stepped core | run-ahead, netplay |

- **An extra says what it is and needs, as data:** its name, version, license,
  interface version, plug points and settings. Its settings are in the same list
  as the core's, under its name, so the menu and every front end show them
  without code for it. If the core does not have what it needs, it is refused
  with the reason.
- **Order is explicit.** Extras at the same plug point run in the order they were
  given, and each can be turned off.
- **Nothing is loaded by itself.** A loaded extra is code that can do all that the
  program can, so no folder is searched for extras, and no game can bring one. The player or
  the front end names each one. The extras that an owner built into an emulator are there
  from the start, and do nothing until the player chooses them
  ([commandments](commandments.md#extras)). An extra can read data, such as palettes, from a
  folder of its own; never code. `--core` uses only what its front end names. For
  libretro, default-built extras are included selectively on a case-by-case basis:
  system-specific extras (such as palettes, LCD color correction, overscan, sprite
  limits, MSU-1, MD+ and HDNes) are compiled into the libretro crate too (as
  `nesemu`, `ngemu` and `vexemu` already do), while front-end-owned features that
  RetroArch provides natively (such as GPU shaders, cheats, rewind and rollback
  netplay) are skipped.
- **A core with no extras does no work for them.** The plug points are always in
  the standard build, so their cost while unused is part of what is measured. Where pixels are on the GPU, they stay there.
- **What was used is shown:** the program's log and its description as data name
  each extra and its version, so a report can say so. The lab refuses extras.
- **Tested like a core:** the test core has each plug point, and forge has tests
  for an extra's side. The same extra gives the same result loaded and linked.

*Not there yet:* this is a draft. Each plug point is made with the first extra
that needs it, and tried with two cores before it is stable.

## For a stepped core

A draft. It becomes code in forge with the first stepped core, and it is stable
once two different cores and two front ends use it:

```rust
pub trait Stepped: Core {
    /// Runs to the end of one frame. No time passes between calls.
    fn step(&mut self, input: &mut dyn Input, out: &mut dyn Output);
    /// The same state and input give the same bytes on every machine.
    fn save(&self, into: &mut Vec<u8>) -> Result<(), Error>;
    /// On an error, nothing has changed.
    fn load(&mut self, state: &[u8]) -> Result<(), Error>;
}
```

`save` and `load` are fast and allocate nothing once running: rewind, and extras
such as run-ahead, can use them every frame. `Output` carries the format and memory chosen at the start,
and can refuse pixels or sound. The core then skips only work that the game
cannot see, which is how the lab, and a run-ahead extra, can run fast.

**Rewind and fast forward** are to be in forge, on top of this trait, for every
stepped core. *Not there yet:* they come with the first one. Standalone has them on keys and buttons that can be mapped, and in the
menu. `--core` and the C API offer rewind as a setting and a call. A front end
that steps the core itself makes it faster by stepping more often, and where the
program sets the pace, it asks the program to. The libretro adapter leaves both to
the libretro front end, which has its own.

## For a live core

It starts, pauses and stops, and makes frames that a front end takes when it is
ready. **It can use the front end's GPU device and give it an image**, and
opening its own window surface is only one way to show that image. When a
front end asks for a frame each time (as libretro does), it gets the newest
one, or "the same as before", and the core's sound sets the pace. A savestate is
taken while the core is stopped.

## libretro, an adapter

Many players already use it, so **every binary has libretro's functions too**,
from one shared adapter in forge that turns its calls into the interface's. **It
is the same for every core.** It uses only the public interface, and no core has
code for libretro. Its `libretro.h` has a permissive license whose notice is kept
(MIT, The RetroArch team; forge's `crates/forge-libretro/src/sys.rs`).

- Stepped: one `retro_run` is one `step`. Settings become core options, the
  picture format and the exact rates are passed on, unchanged frames are sent as
  duplicates, saves go to the front end's save folder, and memory maps are set.
- The size of a savestate is fixed while a game runs, or the core tells
  the front end otherwise. Limits are reported with its "serialization quirks".
- Live: Vulkan through the front end's own device. Rewind, run-ahead and netplay
  are not offered.
- **Handheld link-cable netplay:** where RetroArch defines a standard for a
  console's link cable, the libretro crate follows it through
  `RETRO_ENVIRONMENT_SET_NETPACKET_INTERFACE` and
  `RETRO_ENVIRONMENT_SET_SUBSYSTEM_INFO`. Consoles without such a RetroArch
  standard do not add bespoke libretro link-cable protocols.
- The `.info` file is made from what the core says about itself.
- The adapter follows libretro, and what does not fit goes in the adapter.
  **libretro's limits do not shape our interface.** Where libretro has no way to
  say something (such as a palette for the GPU), the adapter converts it or
  leaves it out, and its documentation says which. The interface keeps it for
  everyone else.
- It is tested without RetroArch: a small host loads the published binary, runs a
  free test program, saves, loads, unloads and loads it again, twice. Its frames
  must be the same as with the core used directly.

**What is there** (forge's `forge-libretro`): an emulator's `apps/<name>-libretro`
crate is one line, `forge_libretro::export!(CORE)`, over forge-app's `Console`. Its
library exports libretro's 25 functions and nothing else. The picture is the
console's, turned into `XRGB8888` where it is and lent. The RetroPad is the standard
pad, by position, through the core's default mapping. A setting that waits for a
reset is used at `retro_reset`. Saves are kept as the app keeps them, in the front
end's save folder under the emulator's name, and a state that is loaded copies the
save first. A state has eight bytes before it (`FGLR` and its length), as a front
end's buffer can be longer, and one without them is read too. `<name>
--install-libretro DIR` copies the library from beside the program, unchanged, with
its `.info`. `forge-libretro-check LIBRARY GAME` is the small host: it plays any
libretro core without a window, and checks its frames after a state and after it
is loaded again, twice. nesemu, snesemu, mdemu and n64emu have it. *Not there yet:* the
same file as the program (the library is a second file beside it, from the same build),
memory maps and `SYSTEM_RAM` (libretro wants a pointer into live memory, and the
interface's memory is read by copying), the mouse and keyboard devices, and a console
that runs by itself (xbemu).

**It is published for each platform that the emulator builds for**, by forge's
`release/` (`emulator-release.yml`), beside the emulator's packages in every
pre-release:

| File | What is in it | For |
|---|---|---|
| `<id>-<build>-x86_64-linux-libretro.zip` | `<id>_libretro.so` and `<id>_libretro.info`, as `--install-libretro` writes them | a libretro front end on Linux: both go in its folder of cores |
| `<id>-<build>-arm64-android-libretro.zip` | `<id>_libretro_android.so`, as libretro front ends on Android name a core, and the same `.info` | a libretro front end on Android that installs a core from a file |
| `<id>-<build>-<arch>-windows-libretro.zip` | `<id>_libretro.dll` (linked statically against the MSVC CRT) and the same `.info` | a libretro front end on Windows: both go in its folder of cores |
| `<id>-<build>-<kind>-macos-libretro.zip` | `<id>_libretro.dylib` and the same `.info` | a libretro front end on macOS: both go in its folder of cores |

The Linux, macOS and Windows packages also have the library beside the program, for
`--install-libretro`. On Android, forge-app's activity code wants an `android_main`, which a
library has none of: the adapter defines one that is never called, as Android loads a library
only when every name in it is found. (A library with both libretro's and the C API's names will
need forge-app to leave its activity out of libraries instead.) Windows builds (`build-windows.sh`,
enabled with `windows: true` in `emulator-release.yml`) publish `<id>-<build>-x86_64-windows.zip`
and `<id>-<build>-x86_64-windows-libretro.zip` by default (`arm64` is available as an opt-in via
`windows_archs`).

### libretro cores in a front end

**A front end of ours can play libretro cores too, on the desktop:** forge's host
(`forge_libretro::host`) loads a `*_libretro` library and its `.info`, and makes it a
forge-app `Core` (`Opens::Loaded`), which is played like ours, with the same window,
menu, saves and states. **A front end loads only the cores that the player put in a
folder that they named.** Nothing is downloaded and no core comes with an app. Android
and iOS do not run code that was loaded from storage, so it is not there.

- A core plays a system of ours as a second choice, by its `.info`, or is a system
  of its own. The player chooses one for a system or for a game.
- A core whose `.info` names files of the console's maker says so. **Nobody asks for
  them or says where they come from.**
- The host draws on the CPU. A core that draws with the GPU (`SET_HW_RENDER`) is
  refused with its reason: it needs the front end's OpenGL context or Vulkan device,
  and its framebuffer shown. One libretro core runs in a process at a time, as
  libretro's callbacks carry no context.

## C

The emuforge interface for every other language, with one small header, and all
that Rust has. Every binary exports it. **It comes with the first stepped core and
before libretro**, as it is how front ends that are not in Rust use our cores. The
handles are opaque, every structure starts with its size so that it can grow, and
nothing global is needed. The version is asked for first. Memory is freed by the
side that made it. A function is never removed or changed within a major version.

## WebAssembly

**Every stepped, CPU-rendered core can also be published as a standalone
WebAssembly module** (`wasm32-unknown-unknown`, with `simd128`), through one
shared adapter in forge (`crates/forge-wasm`, `forge_wasm::export!(CORE)`). It
uses no Emscripten runtime, no `wasm-bindgen` glue and **zero Wasm host
imports**, so browsers, Web Workers and runtimes such as Node instantiate the
`.wasm` directly.

- **Self-describing:** `emuforge_hello_ptr`/`emuforge_hello_len` returns the
  same `hello` JSON as `--core` and the C API (name, version, commit, files,
  buttons mapped to the standard pad, and the full settings schema with
  defaults and `at_reset`), needing no game.
- **Full control, saves and memory:** `emuforge_call` answers the same JSON
  control messages (`settings`, `set`, `reset`, `info`, `memory`, `read_memory`,
  `write_memory`). Pictures are zero-copy RGBA8888 in Wasm linear memory, sound
  is interleaved stereo 16-bit PCM, savestates come from `emuforge_save` /
  `emuforge_load`, and battery save RAM is exposed with a dirty flag
  (`emuforge_save_data_*`) so a browser front end can flush changes to
  IndexedDB.
- **Native file formats in memory:** `core.open(bytes, { name, settings })`
  accepts the emulator's own formats directly (bare ROMs, `.zip` archives via
  `forge-zip`, multi-file `.zip` ROM sets where the core reads `.zip`, and
  `.chd` disc images for `Opens::Discs` cores), with zero Wasm host imports.
  `session.insertDisc(bytes)` puts another disc in while the game runs.
- **Discs read as they are needed:** `core.openFiles(files, name)` opens a game from
  files that the host reads when the core asks: a `.cue` with its tracks, a `.chd`, an
  `.m3u` or a zipped disc, without any of it whole in memory. `FileReader` reads them over
  HTTP in ranges, in a worker, keeps what was read, and fetches ahead.
  `session.insertDiscFiles(files, name)` changes the disc. The module still has no imports:
  the host puts its function in the core's function table, which a core with discs exports
  (`apps/<id>-wasm/build.rs`, as in `ps1emu`). `core.readsFiles` says whether it does.
- **Companion files for extras:** `forge-wasm` supports mounting companion files
  alongside a game for extras that read external data, such as MSU-1, MD+,
  HDNes, palettes and overlays, while keeping zero Wasm host imports.
- **One zero-dependency JS/TS client:** forge ships
  `crates/forge-wasm/js/emuforge-wasm.mjs` (and `.d.ts`), tested in CI against
  `forge-testcore` (`tools/wasm-example.sh`). A web front end such as EmulatorJS
  writes one adapter over this client and gets every stepped core (with its
  settings, controllers, savestates, saves and memory regions) without maintaining
  Emscripten or Rust toolchains.
- **Published beside the native packages** by forge's `release/build-wasm.sh`
  and `emulator-release.yml` whenever an emulator has `apps/<id>-wasm`:

| File | What is in it | For |
|---|---|---|
| `<id>-<build>-wasm32.zip` | `<id>.wasm` (optimized with `wasm-opt -O3` and verified to have zero host imports), `<id>.json` (`hello` plus SHA-256, byte size, license and commit), `emuforge-wasm.mjs`, `emuforge-wasm.d.ts`, `COPYING` and `ATTRIBUTION.md` (plus `<id>-gpu.mjs` for WebGPU/WebGL GPU-offload cores) | web front ends (such as EmulatorJS) and browsers |

- **3D GPU-offload cores and fast accuracy testing:** Stepped 3D cores (`ps1emu`,
  `dsemu`, `n64emu`, `dcemu`) can offload rendering to the browser's GPU via a
  zero-dependency `<id>-gpu.mjs` plugin (WebGPU/WebGL) fed by a compact packet
  stream from the Wasm core. To verify accuracy across a full ROM library
  without slow browser automation or noisy upscaled PSNR, build a native compare
  lab (`apps/<id>-wasm-compare`, as in `n64emu`) on top of forge's
  `forge-wasm-compare` crate: harvest sparse GPU command traces in parallel on
  CPU threads (`discover_roms`, `load_play_inputs`), replay the literal shaders
  extracted from `<id>-gpu.mjs` (`extract_js_template`) on native `wgpu` at 1x
  against the reference renderer with 3x3 edge-jitter-filtered interior-pixel
  checks (`compare_rgba_interior_3x3`, `MemDiffStats`), and binary-search
  offending draw commands in `O(log2(N))` steps (`bisect_first_divergence`).

Live cores (`xbemu`) have no `apps/<id>-wasm` and say so in their
`docs/status.md`.

## Streaming from emuserver

[emuserver](https://github.com/emuforge/emuserver) can run a game on the server and stream
its picture and sound to a browser (its [guide](https://emuforge.org/server/docs/streaming/)).
One `emuserver-session` process runs one game: it loads the core's `forge-c` library (the
one that `apps/<id>-libretro` or `apps/<id>-core` exports), steps it, and hands each frame and
each run of sound to [Selkies](https://selkies.io/), which encodes and sends them. The server
downloads that library from the hub with the browser cores, so a core that publishes it as
forge's release does streams with no work of its own. What a core does:

- **The picture at its own size.** `Screen::pixels` at the size the console draws, after the
  core's own overscan crop, and nothing scaled. The session sizes the stream itself
  (`forge_app::stream`, the one rule for every core): to the game's rectangle on the viewer's
  screen, with whole multiples drawn sharp on the GPU, and a frame that is already that large
  (a 3D core at a raised render scale) as it is.
- **Its shape.** `Console::square` and `preferred_shape` say what the picture's width is for its
  height, as for any front end: the page places the stream by them, and by the player's Aspect
  setting.
- **A GPU core: the frame where it lies.** Where `Screen::accepts_dmabuf` says the host takes
  one, draw the frame into a linear buffer exported with `VK_EXT_external_memory_dma_buf`
  (DRM `ABGR8888`, `DRM_FORMAT_MOD_LINEAR`, rows aligned to 256 bytes), wait for the GPU, and
  hand it to `Screen::dmabuf` (`forge-c` 0.4, `show_dmabuf`). The host encodes it before the call
  returns, so the core keeps the buffer. A host that takes none gets the pixels, as before. xbemu,
  n64emu, dsemu and ps1emu do it (`share.rs` in each GPU crate).
- **On Android and macOS,** a Vulkan core copies its picture into an image of forge's
  `forge-gpu-picture` (an `AHardwareBuffer` with fences, or an `IOSurface`) and hands the frame to
  `forge_app::gpu_picture::GpuPictures`, in its own app and in a front end alike (`forge-c` 0.7).
  That also drops pictures while Android's window is still to come (`Screen::awaits_window`). The
  host gives each picture back once, which can be after the core closed. ps2emu, ps1emu, dcemu,
  n64emu, dsemu and vexemu do it, and xbemu does it on macOS. gcemu, and xbemu on Android, have a
  ring of their own.
- **Performance hints on Android.** `forge-app` reports each frame's work to the system for a core
  that it steps. A core that keeps its own time does it itself, with `forge_app::android_perf`:
  `Stepped` when one thread makes the frames, and `ThreadHints` when its threads do not work in
  frames. No thread is bound to a core, and none gets a higher priority.
- **A core that draws at any size** (vectors) asks `Screen::viewport`: under Auto scaling the
  session answers with the stream's size, once the viewer said how large the game is, and the
  frame is sent as drawn. vexemu's GPU vectors do it.
- **Its frame rate,** which the bitrate follows.

What a core does not do: scale or correct the aspect for a stream, have stream settings of its
own, or pick a bitrate. The Streaming settings are the front end's (`core_settings::STREAM_SETTINGS`,
Auto for the scaling and the bitrate), the same for every console.

**Checking a new core's stream.** Build its library, and run the session with a game, no
network and a dump of what it encodes:

```sh
emuserver-session --core target/release/lib<id>_libretro.so --game GAME --data-dir /tmp/s \
  --frames 600 --dump-h264 /tmp/s/out.h264
ffprobe -v error -show_entries stream=width,height -of csv=p=0 /tmp/s/out.h264
```

Its log says what it streams at (`Stream 256x224 to 1024x896 4x until the screen size is known,
6.0 Mbps (VAAPI, auto bitrate)`), and a GPU core's says `zero-copy`. Then play it in a browser
from an emuserver with `EMUSERVER_NATIVE_CORES_DIR` naming the folder of the library, the stats
overlay on (`F3`).

**Playing a streamed game in a front end.** A front end does not speak Selkies' protocol or
emuserver's itself: forge's `forge-stream` has them, as state machines without sockets, for the
app and the page alike (the game socket, the room, and the stream's receiving side). A front end
plugs in what its platform has: the sockets, a video decoder (WebCodecs in a page, the GPU's or
openh264 on the CPU in an app), the sound and the screen. It says what its decoder takes
(`forge_stream::caps::Decodes`): a page asks WebCodecs the probes of `caps::PROBES`, as Selkies'
page does. Its Streaming settings offer only those encoders, and the room it joins hears them
(`ToRoom::Decodes`), so that its host sees who has no picture. An app asks its own decoders
(`forge_stream::native::decodes`). A stream that gives no picture after all is named in the same
message (`stuck`, such as `H.265 full color`), and `RoomState::cannot_play` has the reason to show. Every streamed game is in a room, with a
link to play and a link to watch; its bar under the game (the frontend's `room_ui`, forge-app's `shell::GameBar`), laid out as
SealSkin's collaboration room, is drawn in the front end's own theme.

## Standalone

**A minimal emulator, as xbemu is today:** a game on the command line, a window,
sound, gamepads, saves, savestates, and the menu overlay for the core's settings.
It has the [base](commandments.md#the-base), and loads the
[extras](#extras) it is told to. It has no library, game browser, box art or
store either: those are for the front ends that others build on our cores.

It is the example of a lean front end, and shows that the interface is enough, so
**it uses only the public interface.** If it needs something more, the interface
gets it and everyone has it. Each emulator has its own binary. A front end for
many consoles loads or launches many of them.

**Each app is also a library** (`apps/<name>/src/lib.rs`), so that a front end
can link several cores' apps into one program, as emuforge's
[combined front end](https://github.com/emuforge/frontend) does on Android. Its
`main.rs` only calls the library. The library has:

- `pub static EMULATOR`, forge-app's `Emulator`;
- `pub static CORE`, forge-app's `standalone::Core`: the emulator and how its
  games are opened (`Opens::Files`, `Discs` or `Paths`), as its own `main` opens
  them. A core that makes its `Emulator` when it starts (n64emu lists the GPUs)
  has `pub fn core() -> Core` instead;
- the desktop `main`, and `android_main` behind a Cargo feature `activity`, on
  by default. A front end takes the app with `default-features = false`, as five
  `android_main`s cannot be in one library.

A front end that links several cores builds all of them against **one forge**
(a `[patch]`): a core has to build against a forge a little newer than its own
pin, so forge-app's public API only grows.

## What others can count on

- **One binary for each platform** has every mode, and comes with the C header,
  checksums and proof of where it was built. Where the system needs the
  launcher, it is beside it. An installer or an AppImage is the same binary in a
  package.
- The interface, the control channel and their specification have a version. A
  breaking change gives a new major version and says how to move. While it is
  `0.x`, it can change at any time.
- A savestate works in every front end of the same core, and later versions
  still read it.
- Cores are GPL-3.0-or-later, or GPL-3.0-only or MPL-2.0 where one says so. forge's part of
  a binary is MPL-2.0, so the core's license is what decides. Whoever gives out an app with one has to follow
  that, and it can affect the whole app when they are linked or loaded. The C
  header says so.
- Reports from people who use other front ends are welcome here. If it also
  happens standalone, look at the core first. If not, look at the mode.

## xbemu today

**It is the example of standalone mode:** a command line, a window and the core's
menu. It was made as a core: its app uses only `xb-core`, and the core makes its
own menu and savestates. It is a live core with its own interface, and the first
test of that kind. It has only standalone mode. Before it has the others:

| Today | Needed |
|---|---|
| Its renderer makes its own Vulkan instance, device and swapchain | to use a front end's device and give it an image. This is in the vendored C, so it also matters for porting the renderer to Rust |
| One game for each process, because the renderer and the sound cannot be started again | to unload and load again. A game that starts another program needs that too, and it stops more games than anything else that is known |
| It paces itself, and `Core::frame` shows the picture | to give out the newest frame without showing it |
| It reads and writes its data folder itself | to use the front end's folders. It keeps its own layout inside |
| The menu is always there, and the core writes its settings file | `--core`: no menu, no keys for it and no settings file, with the settings as data on the control channel |
| Its button mapping is fixed, in its app | the shared [button mapping](#button-mapping) |
| It is an ordinary executable, with its own entry point and packaging | forge's standard wrapping |
| It links ALSA and udev | to find them at run time, when standalone mode or `--core` opens sound or gamepads |
| It is built with `panic = "abort"` | to unwind, so that no panic ends a front end. What that costs is measured |
| Not deterministic | nothing: it is a live core and says so. Rewind and fast forward are not in its base, and there is no run-ahead or netplay by stepping |

**`--core` needs nothing from the renderer** while the program keeps its own
window, so it does not wait for the rest. For use as a library, **loading a game
again in one process comes first:** it also helps the games that stop today.

## Order

1. The first stepped core (NES) with the interface beside it: the specification's
   first draft in Rust and C, button mapping, the test core, and the tests for
   both sides. The
   lab and movies use the same interface.
2. The one binary and its standard wrapping in forge, first with the test core and then with that one: standalone,
   `--core` and the C API, with a small example in another language for each of
   the last two. They are measured from the core to the screen.
3. The libretro adapter in the same binary, with its test host and
   `--install-libretro`. *Started:* the adapter, its host and `--install-libretro`
   are in forge, and nesemu has them, as a second library beside the program.
4. A second stepped core (SNES). What it and the first front ends needed changes
   the interface, and then the stepped part is 1.0. A front end that somebody
   else built on it, from the specification alone, is the best test of it.
5. The first extra, with its plug point and the wrapping for extras. It can come
   earlier, once the one binary works.
6. xbemu: load again, then the front end's device, then the live part of the
   interface, in Rust and C, and the libretro adapter, in its one binary.

xbemu's `--core` can come at any time once the control channel has a draft, and
can be the first to use it.
