# What has gone wrong before

## Running games
- **Without a surface nothing is drawn.** A core without a window can run a game
  and have no picture. Check that you can *see* before you trust a run.
- **A still picture is not a game that is ready.** Fades keep still, and a title
  screen can be up before it takes input. Wait for a screen you know, and for
  it to stay.
- **Something that looks like the game can be a cutscene.** Only a measurement
  that input changes the picture tells them apart, made when the player can
  act. A knocked-down player or a parked car rightly shows nothing.
- **A menu answers input too.** It takes somebody who looked to say it was the
  game.
- **The number of different pictures proves nothing.** A video has many.
- **A picture can be only a message.** 23 of 1,418 Mega Drive cartridges said that they
  are for a console of another region, and the lab counted each as a picture. Look at the
  games with one scene. The cause was the base's rule for regions, which read a
  console's name before the field for the region. Check such a rule against the names
  of many releases, which the emulator itself never uses.
- **The first boot is special.** Without a saved game, many games force a long
  introduction, and a profile alone may not end that. Reach a save once.
- **Do not judge speed while other games run.** How far games get stays the
  same, but a game without a frame limit went from 296 to 72 frames a second.
- **Code that did not change can be slower.** New code for some boards of the NES made
  games on two others 3 and 4% slower, though the core's functions for those boards had the
  same instructions. With each function at a multiple of 64 bytes, it was 0.4% or less
  ([how to check](playbooks/compare-with-base.md)).
- **The same build and game can differ between runs.** Run a failure again before
  calling it a regression. Hosts do not play alike, so test that a game gets
  somewhere and lasts, not that each frame is the same.

- **A movie that loses sync may be right to.** One made on an inaccurate
  emulator fails on an accurate one. Know what it was made on before you change
  anything (guides/movies.md).

- **A loop that waits with `pgrep -f NAME` finds itself,** as NAME is in its own command line, so it never
  ends. One waited for a script that had ended, and its agent looked busy for an hour. Run the work itself in the background, and
  it says when it ends. If there has to be a loop, wait for a process's number (`while kill -0 "$pid" 2>/dev/null`) or for a
  file, with a limit on the time.

- **All worktrees of a repository share one list of stashes.** An agent's `git stash` ended up below another agent's. Nothing was
  lost, as it dropped only its own, by its hash. Commit on a branch of its own instead.
- **A check can be wrong about what may differ.** `reload` said that two games with a clock went on differently after a state was
  loaded. The state was right. What the battery keeps also had the time when the clock was last read. Find out which
  part differs, and whether the older build does it too, before you look for the cause in the new one.

## Finding causes
- **What a game imports is not what stops it.** The kernel functions that xbemu
  lacks are imported by most games and stopped none of them. Games relaunching
  stopped the most, and only running them showed it.
- **Work on causes and not on games.** One cause can stop dozens.
- **Find out what a game reads again and again from the frame in which it stops.** That is mostly what it waits for.
  Its first read of the same address can be long before, and trying values there showed nothing. The Ninja Warriors read one byte more than
  30,000 times. Of 256 values, one let it go on, and that showed that a whole table was in the wrong place.
- **A test that never ran looks like one that shows nothing.** Values were tried at a place in a game's code that this
  release did not have, so nothing changed. It happened with two games. A tool has to count how often its
  change was used, and refuse the result when that is 0.
- **What works in a game is a clue, and the cause is the fix.** A value that lets it go on says what it looks for. Work out what that is for all games.
- **Run a tool that you clean up on what you found before.** When the tools for this were written again for mdemu, they showed that
  something that was already in its documentation was wrong.
- **A test that says less does not lower what another showed.** Not every run
  measures whether the game answers its controls, so a lower stage is no regression by itself.

## From-scratch cores, timing and JIT
- **Fixed-cycle CPU slices can phase-lock onto guest spinlocks.** Stepping a CPU
  in a fixed window (such as `SLICE = 4096` cycles) can align every slice
  boundary with a polling loop of period `L`, starving interrupts inside
  interrupt-masked spinlocks (such as SH-4 `tas.b` loops in `dcemu`). Clamp each
  CPU slice to the exact cycle of the next scheduled hardware event or IRQ
  deadline instead of relying on an arbitrary fixed step.
- **Zero-cycle synchronous DMA and peripheral IRQs race with driver epilogues.**
  Completing a DMA transfer and raising its IRQ immediately on the trigger write
  can invoke the guest ISR before the caller finishes its post-trigger setup
  (writing a "waiting for callback" state, updating a queue, or unmasking IRQs).
  In `dcemu`, 0-cycle Maple, CH2, and G2 DMAs deadlocked commercial games and
  triggered reentrant-interrupt collisions. Defer completion by realistic bus
  latency, expose the deadline in `next_event_cycle` and interrupt-level checks
  (`irl_level_at`), and flush completion on status register reads once due.
- **Deferred slice-end DMAC writebacks clobber freshly programmed channels.** If
  channel progress or completion is written back to DMAC registers only at the
  end of a CPU slice, a guest that polls or reprograms that channel mid-slice
  will have its new addresses, counts, or flags overwritten when the slice ends.
  Flush pending DMAC state (`sync_dmac`) before any guest read or write of DMAC
  registers.
- **Intra-slice HLE or DMA writes to code RAM leave stale JIT blocks live.** If
  a syscall hook (`on_pc_hook`) or DMA loads an overlay into executable RAM and
  the JIT keeps running the rest of the current slice before invalidating
  cached blocks, the guest can jump into stale translated code within the same
  slice (`JoJo's Bizarre Adventure` in `dcemu`). Expose a bus flag (such as
  `Bus::needs_jit_invalidation()`) so the JIT exits the slice immediately after
  any hook or DMA mutates code RAM and flushes affected blocks before the next
  guest instruction runs.
- **GPU backends must drop 3D scanout when the CPU draws 2D over a back buffer.**
  Games that submit a 3D pass to a back buffer, CPU-blit 2D graphics (menus,
  video, or DirectDraw) directly into VRAM over it, and flip the display scanout
  register (`FB_R_SOF1`) will lose the 2D layer if a hardware GPU backend keeps
  presenting its own 3D image. Track CPU and DMA VRAM writes against pending
  GPU writebacks and active display ranges, and switch back to direct 2D VRAM
  readout whenever the display flips to a CPU-modified buffer.

## WebAssembly and 3D GPU backends
- **Evaluating triangle attributes at `(x - 0.5, y - 0.5)` without co-shifting vertex
  geometry breaks `C0` continuity across shared edges.** Two triangles sharing a
  vertex have different per-plane gradients `(dA/dx, dA/dy)`, so offsetting attribute
  evaluation independently of the vertex positions produces different RGB and Z values
  at the same shared vertex (visible as false polygon creases on curved models and
  coplanar shadow cracks in `n64emu`). Co-shift the triangle geometry by
  `+0.5 / scale - eps` and evaluate attributes unshifted at `(x, y)` so shared edges
  remain mathematically `C0`-continuous in color, texture, and depth at every render
  scale.
- **Upscaled non-repeating bilinear 2D blits (`TexRect` strips) bleed across tile
  edges.** Hardware 2D blits sampled with bilinear filtering at `scale > 1` sample
  outside the active sprite strip if the sub-pixel texel bias stays fixed at `0.5`
  native pixels or if wrapped strips are not clamped. Scale the texel bias to
  `0.5 / scale` and clamp non-repeating wrapped bilinear strips to the tile bounds.
- **Use a 1x 3x3 interior-pixel oracle and `log2(N)` draw-op bisector instead of raw
  upscaled PSNR for 3D WASM GPU sweeps.** Raw upscaled PSNR is dominated by harmless
  1-pixel silhouette tie-breaking and cannot pinpoint which draw call diverged.
  Harvest compact GPU command traces on CPU threads, run the literal `<id>-gpu.mjs`
  shaders at 1x on native `wgpu` against the reference renderer with 3x3 interior-pixel
  filtering (`forge-wasm-compare`), and binary-search (`bisect_first_divergence`) to
  isolate exact failing draw commands and render states across hundreds of games in
  seconds.

## Comparing a port with its base
- **A run of no games can look like a good one,** when a drive is not mounted. One
  wrote over the results before it. A tool stops when there are no games, and
  replaces results only when a run is whole.
- **Memory that a game never wrote matters.** With zeros in the name tables at
  power-on, and not the base's `$FF`, three games had other memory, and three
  had other pictures.
- **Catching up is not free.** A port that brought its PPU up to date at each write
  to a mapper, and not only when a register changed as the base does, also did
  DMA early. The games' timing was then different.
- **A few games do not stand for all.** In a small sample, games of one mapper
  differed in 1 to 8 frames. In the whole library, one differed in 641.
- **How you measure can be the difference.** Sound with only one channel began
  differently, as a filter settled from another level. With all channels,
  it was the same. A base's front end can also draw on the picture (a crosshair).
- **A game can need another input device.** Of 126 that differed at first, 38 were
  for a light gun, a mat or four players. The header says so.
- **After a restart, the CPU's governor and boost can be other ones.** Look before
  each measurement, and write them down.

- **A setting's default is not the choice that sounds right.** A port took the behaviour
  named after the console's chip, and the base's default was that of a later one.
  In a sample of 198 files, 76 differed, mostly for this alone. Read each
  default in the base's code.
- **Put a deliberate change back to see what it explains.** Two fixes were suspected, and
  undoing each in a copy changed nothing, so the cause was elsewhere. For a
  third change, the copy with it undone was the same as the base.
- **A comparison that finds nothing can be unable to find anything.** Plant a few
  faults in a copy, and see that each is found.
- **A picture can agree dot for dot and have the wrong colours.** `forge-bench lockstep` lets each
  colour stand for any other, and an earlier check of nesemu looked at one byte of each dot. Every
  hue was turned by 15 degrees, and a person saw that the sky was purple. Compare all three
  bytes of some pictures with the base once, with the same palette chosen there.
- **Sound with different rates cannot be compared sample by sample.** The same sound had
  a correlation of 0. Resample to the exact rate: one rounded to a whole number
  drifted until it looked like a fault.

## Apps
- **Escape in a page of the menu closes all of it,** and so does a reset. A script that
  presses Escape again opens it, and its next keys go somewhere else.
- **What the menu says about the game can change** when the game is reset, such as the
  console's region.
- **The press that chooses Resume reaches the game** unless it is hidden until it
  is let go. The press that becomes a new button also selects in the menu,
  unless it is taken there.
- **"It looks like the other one" was not checked.** A menu with another's colours
  had other sizes, order, places and messages. Compare what the two draw, dot
  for dot, and keep that as a test.
- **What is written twice becomes different.** A second app had no double click, no
  W A S D, no second Enter key, and keys that did nothing in the menu. Before an
  app is like another, **list everything that the first one does, from its
  code,** and test each thing. A tool that cannot do something (a click, two
  keys at once) hides that it is missing.
- **New defaults do not reach players who already have a file.** Bring the file up
  to date, and keep what they chose.
- **A blended overlay can make the window transparent** on Wayland. Leave the
  window's own alpha as it is.
- **A pause without a menu looks like a hang.** What stops the game has to show
  why.
- **A front end's `--data-dir` is not where its cores keep their data.** On the desktop each
  core keeps it where its own app does, so a test of the front end saved a state and changed
  a setting in the person's own folder. forge's `drive.py` gives the app a data home of its
  own (`XDG_DATA_HOME`) now. A tool that tests an app keeps every folder of the person's out.
- **A hidden screen does not hide a program that finds the desktop by itself.** RetroArch,
  started by `drive.py` without `WAYLAND_DISPLAY`, connected to `wayland-0` in the runtime
  folder and opened its window on the person's desktop. `drive.py` gives the app an empty
  runtime folder of its own now (`XDG_RUNTIME_DIR`), and a program's own config should name
  its X11 driver too. Read the log for which display it used.
- **One key can be two things in a message.** The control call `set` named its setting
  `id`, which a client also used to number its calls, and the setting was lost. Give every
  argument a name that no envelope uses.

- **A `[patch]` only counts in the top workspace.** xbemu had a fix for the `pulseaudio` crate that way. forge's
  app used the same crate without it, so nesemu's sound thread cleared 1 MiB 469 times a second. A patch in forge would not
  have reached the emulators either. Put such a fix in forge's own code, and look at `cargo tree` in an emulator.
- **"Sound short 0 times" can also mean that there is no sound.** It is counted when the device asks for more. The old
  sound thread ended when a signal interrupted its wait (stopping the app and going on was enough), and then nothing
  asked. Attaching `strace` did it too. Start the app under it, and count the messages that are sent.

- **A run in a window can wait forever when the screens are asleep.** With both screens off, a nesemu run on Wayland
  stayed in `eglSwapBuffers` and never got to its last frame. Keep the screens on for timed runs, check that each one has all its
  frames, and give it a time limit.

- **Discarding unpresented `Screen::share` frames into `released_ids` permanently deadlocks the GPU queue.**
  In `forge-app`'s OpenGL/Vulkan interop, OpenGL only waits on a shared slot's `ready` binary semaphore when
  `screen.shared(pic)` is actually called, and only signals `released` when another `screen.shared(...)` or
  `screen.pixels(...)` replaces it. If a `Pace::Own` core drops unpresented frames queued between its worker
  and UI threads (for example during `load_state` or `reset`) and pushes their slot IDs into `released_ids`,
  Vulkan will wait forever on an unsignaled `released` semaphore when the ring wraps, locking up the worker
  and UI. Either consume each discarded slot's signaled `ready` semaphore on the Vulkan queue and return the
  slot to its fresh (no-wait) state, or reset the shared ring; and only mark a currently held slot released
  after `screen.pixels(...)` has actually run.

- **macOS `codesign` validates bundle subcomponents when signing the main executable.**
  `codesign ... "$app/Contents/MacOS/"*` expands alphabetically, so any emulator whose name sorts
  before `lib<id>_libretro.dylib` (`at00emu`, `cvemu`, `gbaemu`, `gbemu`, `ivemu`) failed with
  `code object is not signed at all` in its dylib subcomponent. Always sign nested `.dylib` files
  first, then the main executable, then the `.app` bundle, and verify with `--deep --strict`
  (`forge/release/build-macos.sh`).
- **GitHub's hosted macOS arm64 pool drops jobs under burst load.** Pushing many emulators at once
  can leave macOS jobs queued until GitHub cancels them without ever acquiring a runner
  (`runner_name == ""`, 0 steps). `forge/tools/announce.py retry` (called from `build-report.yml`
  with `actions: write`) detects runner-starved jobs and retries only the failed jobs up to 3 times
  with exponential backoff + per-repo jitter (2m, 5m, 10m). Real build, test, or packaging failures
  are never retried.
- **macOS gives a gamepad's home button to an app, and not to a bare program.** forge-app asks for it
  (`preferredSystemGestureState`), and the same build opened the system's game overlay, or a Game Center
  sign-in, when it was run from a terminal. As `<emulator>.app` it opened the menu. Test what a player gets
  on a Mac with the app that `build-macos.sh` makes.
- **A macOS window shown before winit's event loop runs breaks the app.** The window for picking a game,
  shown first, made macOS finish starting the app before winit listened: there was no menu (no Quit), and
  the game's window opened behind everything. What the system shows goes in the event loop, once it has
  started (forge-app's `Picking`).
- **macOS has bash 3.2,** without `mapfile`, and with `set -u` it takes an empty array as unset. The
  harness's own scripts keep to what it has (`lines_into`, `${a[@]+"${a[@]}"}`).
- **Native Linux `cargo clippy` and `cargo test` miss Android, Apple, Windows, arm64, and WebAssembly `#[cfg]` breakages.**
  Private-module calls, missing JNI type annotations, `#[cfg(target_os = "android")]` visibility bugs
  in `forge-app` and `frontend`, and `#[cfg(not(all(target_arch = "x86_64", unix)))]` fallback-stub
  drift in `n64-vr4300-jit` all passed x86-64 Linux checks and broke release builds on other targets.
  Always keep a `targets()` step in `tools/check.sh` (cross-checking `crates/*-core` on
  `aarch64-unknown-linux-gnu`, `aarch64-apple-darwin`, `aarch64-linux-android`, and
  `x86_64-pc-windows-msvc`, plus `apps/*-wasm` on `wasm32-unknown-unknown`), run `tools/check.sh`
  in `repos/frontend`, and run the multi-target `forge-app` checks in `repos/forge/AGENTS.md` before
  committing.
- **In `emuserver`, unlocked Cargo commands against a drifted local `../forge` or `../frontend` poison `Cargo.lock` for CI.**
  CI checks out the exact sibling commits in `deps.txt` (`tools/deps.sh`) and builds everything with `--locked`.
  Running `cargo fetch`, `cargo update`, or unlocked `cargo build`/`cargo test` while local `../forge` is ahead of
  `deps.txt` can add or change dependency edges (such as new `forge-app` crates) in `Cargo.lock` and
  `session/Cargo.lock`, causing `cargo ... --locked` to fail immediately in CI. Always run `tools/check.sh` in
  `repos/emuserver` before committing or pushing: it stages the exact `deps.txt` commits when sibling checkouts
  differ and runs all `--locked` checks against them.

## Savestates and packages
- **Check loaded values against the hardware, and test that good states pass.** A check
  that refused every good state was found by the test that goes on from one. It was
  right: the base never noted when it last brought its sound chip up to date.
- **A cartridge's battery memory can also be what the game works with.** Putting the
  newest save back after a state was loaded could break the game that was
  running. The state has that memory, and the save from before is copied.
- **Reloading a savestate can desync derived timers, JIT limits and GPU caches.**
  Three reload bugs turned up in `dcemu`:
  - Re-derive cached clock dividers and timer periods from loaded control
    registers (or check divider lookup tables) so timers do not resume at wrong
    rates after load.
  - When a JIT caches the slice cycle limit in a host register across blocks,
    reload that limit whenever an IRQ deadline narrows or a state is restored,
    or the JIT will run past scheduled interrupts.
  - If a hardware GPU backend keeps 3D render targets, tile/scene state, or
    "last frame was 3D" flags outside the core's serialized state, invalidate
    and resync backend caches and registers on load so stale frames or missing
    geometry do not survive a reload.
- **Somebody else can work in the same checkout at the same time.** A logo was put
  there and committed, and then new files with the same names were written over
  it. Look at the folder and at `git status` and `git log` just before writing
  new files. **An `M` where an `A` was expected means stop, before the commit.**
- **A base under a free license can have the console maker's boot ROMs in it.** Two
  had the same ones, and the text in one of them named its maker. The license of
  the base does not cover them. Look before porting, and leave them out.
- **A sound chip can have a ROM too, and a base can have a dump of it.** One had the
  instruments of a chip as a small table in its code, with a comment that said so. It is
  the chip maker's, like a boot ROM. Read the comments above every table of bytes.
- **The license of a library today can say nothing about an old version of it.** A
  base's sound was made from an early one, and no terms were found for that version.
  Find the terms of the version that was used, or leave that part out.
- **A library for one file format can bring a license that asks for a line** in the
  documentation (the IJG's, for JPEG). Read what `cargo deny` refuses before
  allowing it.

## One binary
- **A libretro front end never launches a core.** It loads a library into its own
  process, so no flag can reach it.
- **glibc refuses to load an ordinary executable** ("cannot dynamically load
  position-independent executable"), even if it exports the right names. A
  library with an entry point can be both run and loaded
  (guides/frontends.md).

## Data
- **Do not pack during a sweep.** A game that is still running has a record that
  says "crashed", for the case that it never writes its own.
- **A ZIP can have more than the game.** One has another chip's ROM before it, and the lab
  ran that, and would have published its hash as the game's. Look at what ZIPs with several
  files give before the first results.
- **A list of games needs the tags that it allows, and not the ones it leaves out.** New kinds
  of re-release have tags that nobody thought of. The same data can also be there under
  an aftermarket name, and then it is not a retail game.
- **A build that failed leaves the program from before,** and a run of that looks like a
  result. Stop at the first thing that fails, and refuse a program that is older than
  its sources.
- **Finding out which game it is does not need all of the file.** A lab read each disc's ZIP
  in full three times, and six minutes of a sweep went by with nothing to see. Reading only the disc's
  start gave the same ids for all 565 discs, in 0.4 seconds and not 370. Compare every id
  with the old ones before such a change is used: another id is another game, or none.
- **A file that cannot be read says nothing about its game.** What found damaged files was the
  reading in full, so without it they would have been published as games that do not start. And one
  that could not be identified in its game's own process was already noted as a crash. Such a file has no result, and is
  counted. When something is made faster, look at what else the slow way did.
- **A name on a disc can be cut, odd or missing** (`LOTR3`), and so can a file's.
- **Compressed and trimmed images do not match whole-disc hashes.**
- **Never make room for as much as a file says.** First check the number against what
  the file can hold, and what the thing can be. xbemu's disc images had this rule. A
  library for CHDs does not: a damaged header made it reserve 32 GB, and run for
  ten minutes before it was stopped. `forge-disc` checks the header before the library
  sees it. Test every reader of files with damaged ones, with a limit on time and memory
  (`ulimit -v`, `timeout`).
- **A name or a commit is not an order.** Batches of one day were sorted by their names, so by the
  digits of their commits. mdemu's newer results were taken as the older ones, and the site said of 33
  games that they may have broken, such as one that had gone from no picture to its game. Only one had got
  worse. nesemu had two in the wrong order too. Every check had passed, and the workflows had ended well: it
  was seen by reading a page. What has to be in order says when it was made, and what cannot be put in order is refused.
- **The first fixes were workarounds:** the time in the names of new batches, and a new sweep only to
  get such a name. Neither put right what was published. The format was what was wrong.
- **A copy of shared code misses its fixes.** xbemu's lab packed its results with a copy of
  forge's code, so a new format did not reach it. It uses forge's now. Adding the missing field would have
  passed the checks, and the next change would have missed it again. After a change to the
  format, each lab packs copies of some records into a folder of its own, and `forge check` reads that in a copy
  of the database. Never publish such a pack.
- **Logs name files on the person's machine.** Never publish them.
- **Results name a commit.** Squashing or rebasing it away makes them impossible
  to reproduce.
- **Building a whole emulator before the first commit hides how it was made.** When an
  emulator is built across steps (core, CPU, HLE BIOS, apps, docs, optimization) without
  committing along the way, everything lands in one commit at launch—losing the audit
  trail and making `git bisect` useless. Commit the scaffold and license first, then each
  milestone as its tests pass (`guides/playbooks/new-emulator.md`). `./harness launch`
  refuses an emulator repository with only one commit.
- **A ROM's file can be all that says which hardware it is for.** 180 of No-Intro's Game Gear files have no Game
  Gear code in their header, and some with one run in the Master System's mode. Only `.gg` and `.sms` tell
  them apart, so msemu opens games by their path (`Opens::Paths`) and the file's name decides.

## Several agents at once
- **An agent's commit can take another agent's work.** Two agents in one repository: one staged a file's
  deletion, and the other's `git commit -a` took it, so that commit did not build. Each agent stages and
  commits only the paths that it changed, by name.
- **Idle build folders, old sweeps, worktrees and perf dumps grow past 200 GB fast.** Across two dozen
  Rust repositories, each `repos/*/target/` can hold 5 to 26 GB of stale incremental hashes and one-off
  cross-targets, alongside gigabytes of old `.harness/lab/` sweeps, packed batches and `perf.data*` files.
  Run `./harness clean REPO --yes` (or `cargo clean`) when finishing a repository and remove temporary
  worktrees, baseline binaries and raw perf dumps as you go, after checking that no other agent is
  actively building in that repository ([rules](rules.md#cleaning-up-local-artifacts)).

## GitHub
- **Browsers cannot fetch a release's files** (no CORS headers). Pages can serve
  them.
- **A repository has one Pages site,** and a deploy replaces all of it.
- **A workflow's own token cannot start one in another repository, and GitHub drops most scheduled
  runs.** Even with a 15-minute cron, `hub` and `emuforge.github.io` only ran every 8 to 14 hours.
  To publish immediately, the shared workflows (`build-report.yml`, `database-media.yml`, and
  `hub`'s `publish.yml`) dispatch `publish.yml` using an organisation GitHub App scoped only to
  `Actions: write` on `hub` and `emuforge.github.io` (`EMUFORGE_PUBLISH_APP_ID` /
  `EMUFORGE_PUBLISH_APP_KEY`), with an hourly schedule as fallback. If those secrets are unset or a
  dispatch fails, run `gh workflow run publish.yml -R emuforge/hub` and/or
  `gh workflow run publish.yml -R emuforge/emuforge.github.io` by hand.
- **A job cannot say how its own run ended.** A nesemu build passed and then
  failed to publish, which a last step in publishing would never have reported.
  What reports a run is another workflow, on `workflow_run`. That one is found
  by the first one's name, so an emulator's checks are always called `CI`.
- **A download fails now and then, and one failure ended a whole build.** GitHub answered one download
  of the AppImage runtime with an error in three builds in two days. Whatever fetches something is
  tried again: forge's `release/retry.sh`, or a loop where that is not there. **Building, tests, checks
  and publishing are not,** as that would hide a fault. `curl --retry` leaves out some
  errors, and `--retry-all-errors` is not in the curl of the build's image (7.61). `curl | sh` hides
  a failed download. `docker build -q` hides the reason, so its log is shown when it fails.
- **"Resource not accessible by integration" (403) when a build publishes is not a network failure,
  and running it again does not help.** On 2026-12-01, two builds could not publish: a change to the emulator's
  `.github/workflows` was pushed while they ran. The times say that GitHub lets no
  workflow's own token tag a commit whose workflows are not those of main. Builds of commits with the same
  workflows did publish after newer pushes. So a commit's build is lost when this happens.
  **Let the emulator's running builds end before you push a change to its workflows**
  (`gh run list -R emuforge/EMULATOR`). Workflows that are in forge do not have this problem.
- **A pull request from a fork gets no secrets.** `pull_request_target` gets
  them, so it must never check out, build or run what is in the pull request. **GitHub does not start
  `pull_request_target` in a public repository** without an Actions policy for it (`startup_failure`,
  and only the run's page says why). A workflow that needs a secret runs after the pull request's own
  workflow instead (`workflow_run`), as a database's Announce does, and finds the pull request by the
  commit or the fork's branch, as a pull request from a fork is not named in the run.
- **You cannot approve your own pull request,** and an agent that uses your
  account is you.
- **Point a domain at Pages only when it is verified or claimed.** Until then
  somebody else can take it.
