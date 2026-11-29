# Cores and front ends

**An emulator is a core: a library that others build on.** emuforge has one
simple front end of its own. Everyone else can use the cores in theirs, through
RetroArch and other libretro front ends, C, or Rust. Ours gets nothing that
theirs cannot have.

```
                      a core (<emulator>-core)
                                │
                  one Rust interface for all cores
                                │
     ┌──────────────┬───────────┴───┬──────────────────┐
  libretro        C API          our app          lab and movies
  RetroArch,      any language   simple, gamepad  no window,
  others                         first            no speed limit
```

The four at the bottom are written **once, in forge**, for every core. An
emulator writes only its core. A new core then works in all of them, and a fix
to one of them reaches every core. They are separate crates, so a core is never
built with a window, sound or gamepad library.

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
| Rewind, run-ahead, netplay, movies | yes | no, and it says so |
| More than one at a time | MUST | SHOULD. It says so if it cannot |

Use *stepped* unless the console cannot be emulated that way at full speed on
modest hardware.

## What every core has

- **About itself:** name, version and commit, console, file types, controllers,
  and **what it can do**, as data (its kind, savestates, deterministic, more than
  one at a time, GPU needs, cheats). A front end shows only what a core says it
  can do. What a core claims is tested.
- **Loading:** a game from bytes or from something that reads it in pieces, so
  that a disc need not fit in memory. The firmware and BIOS it needs, by name and
  hash, so that a front end can say what is missing. **Unloading and loading
  again works in one process**, as front ends do that all the time.
- **Picture:** its size, its largest size, shape (aspect ratio), format, and
  *exact* frame rate as a fraction. Any of them can change while running. "The
  same as before" is an answer too, so nobody copies a frame twice.
- **Sound:** interleaved 16-bit stereo, with its exact rate. The front end
  resamples and paces.
- **Input:** controllers described as data (each button has an id and a name), so
  that a front end can show and map them. A stepped core can ask for input
  when the console reads it, for low latency and for movies.
- **Settings:** one list as data (id, name, help, values, default, and whether a
  change is immediate or needs a restart). The core's menu, libretro's options and
  the C API are all made from it, so they cannot differ.
- **State:** a savestate is bytes, with a version. Save data (battery, memory
  cards, hard disks) goes through the front end's storage. A stepped core does
  no file access itself.
- **Memory** by name, for cheats, achievements and tools.
- **Errors** are values with text a player understands. No core ends the
  process, and no panic crosses into C.
- **Logs** go to the front end.

**The menu.** A core with its own menu (xbemu) draws it, so that the menu is the
same everywhere. **A front end can turn it off** and show its own, made from the
settings. RetroArch has a menu, so it is off there by default. Whatever the menu
can do, the interface can do.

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

`save` and `load` are fast and allocate nothing once running: rewind and run-ahead
use them every frame. `Output` can refuse pixels or sound. The core then skips
only work that the game cannot see, which is how run-ahead and the lab run fast.

## For a live core

It starts, pauses and stops, and makes frames that a front end takes when it is
ready. **It can use the front end's GPU device and give it an image**, and
opening its own window surface is only one way to show that image. When a
front end asks for a frame each time (as libretro does), it gets the newest
one, or "the same as before", and the core's sound sets the pace. A savestate is
taken while the core is stopped.

## libretro

It reaches the most players, so **every core is a libretro core too**, through
the shared shell. The shell is a C library (`cdylib`) that turns libretro's calls
into the interface. Its `libretro.h` has a permissive license whose notice is
kept.

- Stepped: one `retro_run` is one `step`. Settings become core options, the
  picture format and the exact rates are passed on, unchanged frames are sent as
  duplicates, saves go to the front end's save folder, and memory maps are set.
- The size of a savestate is fixed while a game runs, or the core tells
  the front end otherwise. Limits are reported with its "serialization quirks".
- Live: Vulkan through the front end's own device. Rewind, run-ahead and netplay
  are not offered.
- Each core has a `.info` file, made from what it says about itself.
- The shell follows libretro, and what does not fit goes in the shell. **libretro's
  limits do not shape our interface.**
- It is tested without RetroArch: a small host loads the library, runs a free
  test program, saves, loads, unloads and loads it again, twice. Its frames must
  be the same as with the core used directly.

## C

For other languages and apps, with one small header. The handles are opaque,
every structure starts with its size so that it can grow, and nothing global is
needed. The version is asked for first. Memory is freed by the side that made it.
A function is never removed or changed within a major version. It comes after
libretro, when somebody needs it: many front ends can use libretro already.

## Our front end

**Simple, and good enough for most people.** Choose a game, and play with a
gamepad, with sound, saves, savestates and the core's settings. It starts by
showing that the interface is enough, so **it uses only the public interface.** If
it needs something more, the interface gets it and everyone has it. It is one
program in forge. First it is built for each emulator, and later it can have all
the cores. It will have no library manager, box art, shader collection or store:
others do that well, and can use our cores.

## What others can count on

- Each core's builds have the libretro core and its `.info` file beside the app,
  for each platform, with checksums and proof of where they were built.
- The interface has a version. A breaking change gives a new major version and
  says how to move. While it is `0.x`, it can change at any time.
- A savestate works in every front end of the same core, and later versions
  still read it.
- Cores are GPL-3.0-or-later. Whoever gives out an app with one has to follow
  that, and it can affect the whole app when they are linked. The shells say so.
- Reports from other front ends are welcome. If it also happens in ours, the
  problem is in the core. If not, look at the shell.

## xbemu today

It was made as a core: its app uses only `xb-core`, and the core makes its own
menu and savestates. It is a live core with its own interface, and the first
test of that kind. Before it can be a good libretro core:

| Today | Needed |
|---|---|
| Its renderer makes its own Vulkan instance, device and swapchain | to use a front end's device and give it an image. This is in the vendored C, so it also matters for porting the renderer to Rust |
| One game for each process, because the renderer and the sound cannot be started again | to unload and load again. A game that starts another program needs that too, and it stops more games than anything else that is known |
| It paces itself, and `Core::frame` shows the picture | to give out the newest frame without showing it |
| It reads and writes its data folder itself | to use the front end's folders. It keeps its own layout inside |
| The menu is always there | to be turned off, with its settings as data |
| Not deterministic | it says so, and so has no rewind, run-ahead or netplay |

**Loading a game again in one process comes first:** it helps libretro and the
games that stop today.

## Order

1. The first stepped core (NES) with the interface beside it, the lab and movies.
2. The libretro shell on that core, with its test host.
3. Our front end on the same interface.
4. A second stepped core (SNES). What it needed changes the interface, and then
   the stepped part is 1.0.
5. xbemu: load again, then the front end's device, then the live part of the
   interface and its libretro core.
6. The C API, when it is needed.
