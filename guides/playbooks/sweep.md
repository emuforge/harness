# Run a library

Only the person's own games, in the folder they named. Of those, only the
[games that databases have](../rules.md#games): retail, unlicensed ones only where
an owner decided so, and none that are or could be pornographic.
Choose them before the sweep, and tell the person how many are left out.

1. `./harness library SYSTEM FOLDER [FOLDER...]`, once. It stays on their machine. A system with games in more
   than one folder, such as msemu's Master System and Game Gear, names them all, and each sweep runs them all. A lab made with `forge-sweep` never opens
   a file or folder whose name has `[BIOS]` or `(Enhancement Chip)`. **nesemu's lab does not have this rule yet.**
2. **Ask how much of the machine to use** before more than a few games, and say
   how long it takes: games x seconds / jobs. Stop when they say so. What is
   done is kept, and the next sweep goes on from there.
3. `./harness sweep EMULATOR --jobs 4`. The build's commit must be on GitHub, and
   without changes, for the results to be published.
4. `./harness summary EMULATOR` groups the failures by cause. Compare them with
   the site: a game that did better there is run again first
   ([fix-regression](fix-regression.md)).
5. Tell the person what was run, what stopped, the causes that stop the most
   games, and what is new since the last results.

A sweep says how far games get, and nothing about their speed. Each result has its
evidence ([what each one needs](https://github.com/emuforge/forge#rules)):

- **Responds:** the lab measured that the controls change the picture. On a deterministic
  console it can do that with nobody there, from one state with different buttons.
- **In game:** that, and an agent or a person saw that the picture was of the game and
  not of a menu.
- **Playable:** it was run to its end, by a movie whose ending was seen (with credit to its
  authors), or by a person who played it.

Then [publish](publish-results.md), or [work](work-on-issue.md) on the cause that
stops the most games. After a fix, run the games it stopped
(`--again OUTCOME`), and some that worked. Once older sweeps in `.harness/lab/EMULATOR/`
are superseded or published, remove them with `./harness clean EMULATOR --yes`.

## Scaling and bucketing large libraries

For large libraries (hundreds or thousands of discs) on GPU-accelerated cores:

- **Benchmark lane count before sweeping the whole library.** On a small slice
  (for example 20 to 50 titles), step `--jobs` up while watching GPU compute
  utilization and VRAM headroom until throughput plateaus. On an RTX 3060,
  moving `dcemu-lab sweep` from 6 to 16 Vulkan lanes cut a 1,583-title sweep
  from ~25 minutes to ~11 minutes with identical outputs.
- **Bucket failures by telemetry signature (`buckets.json`).** Do not inspect
  failing titles one by one. Group failures by machine state: MMU active or
  not, stuck PC range, render count, DMA and syscall counters, audio output,
  and regional sibling splits (where one region boots and another stalls).
  Split `went_black` titles into early stalls (for example last picture before
  15 seconds) versus late logo fades so real freezes stand out from normal
  transitions. One bucket often shares a single root cause that fixes dozens
  of titles in one commit, and separate buckets can be diagnosed in parallel.
- **Run a full-library verification sweep after timing, DMA, HLE BIOS, or JIT
  changes.** Targeted re-tests (`--again OUTCOME` plus a small sample) catch
  direct breakage, but miss phase-dependent and cross-subsystem regressions
  (in `dcemu`, full verification sweeps caught intra-slice JIT overlay
  invalidation and G2 DMA stall regressions that targeted checks missed). Diff
  picture counts, audio regressions, and early `went_black` counts against the
  previous sweep before calling a wave done.
