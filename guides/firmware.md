# How a console's own program is replaced

Many consoles run a program of their maker's: a BIOS, a boot ROM, the firmware of a
chip. **No player ever needs it.** Our own replacement is part of the core
([commandment 3](commandments.md)): open source, documented, and written by us.

**It is written from what the original is seen to do, and never from its code.** Nobody
disassembles or decompiles it, and none of its bytes are copied. What it does where it
meets the game and the hardware can be watched while it runs, from a dump of the
developer's own console. This can take longer, and be less exact, than reading its code.
We accept that: every part of the replacement then rests on something that anyone with
their own dump can see again, and it is ours.

[Porting](porting.md#what-the-console-itself-runs) has the lessons of the replacements so
far: doors into the middle of a BIOS, arguments after the call, where the replacement keeps
its state. They are for every console.

## Arcade boards

A BIOS here means a console's own program, like a PlayStation's. An arcade game's set
holds what its board runs, and **every file in the game's own set is game data**: a boot
ROM, a board BIOS dumped with the game, the program of an MCU or a sound chip. It is
loaded and used like the rest of the set, and compared with other emulators that run it.
Drawing a line inside a board would end in writing every game from scratch.

**A separate set that holds only a BIOS or a chip's program** (such as `neogeo`, `pgm`,
`skns`, `nmk004` or `isgsm`) is never required: our replacement stands in for it, and the
file is used when the player has it.

## What it rests on

In this order. Most of a BIOS is found with the first three, and the fourth is for what
they cannot show.

1. **Public documentation** and the data sheets of the chips.
2. **What games do from outside:** what they call, what they pass, what they read of it,
   where they wait. mdemu's [`tools/bios.py`](https://github.com/emuforge/mdemu/blob/main/tools/bios.py)
   and cvemu's `cvemu-dev os7 --plays` log that.
3. **What an agent knows of the original from its training,** for every console. It is a
   guess: a game has to show it before it stays.
4. **The original, running, watched at its boundary** ([below](#watching-the-original)).

**Never used:** a disassembly or decompilation of it (also one somebody else published), a
listing of its code, the maker's confidential or leaked documents and SDKs, and another
emulator's replacement of it, unless its license allows a [port](porting.md) and an owner
decided to port it.

## Watching the original

**From a dump of the developer's own console.** A copy that was downloaded or given by
somebody else is not used, and none is ever shared, asked for, offered or linked
([rules](rules.md#games)). The tool checks the file against the known good dumps' hashes, and
says when it does not know it. A dump stays on the developer's machine, outside every
repository.

It runs in one of two places:

- **In our own emulator, in its developer program,** behind a Cargo feature that is off by
  default ([below](#the-developer-switch)). This is the best place: the rest of the machine is
  the same on both sides, so a difference is the replacement's.
- **In another emulator, as a closed box,** through what it offers its users: a debugger, a
  trace, scripting or memory views. Its source is not read or changed
  ([from scratch](from-scratch.md#how-it-is-tested)).

### What is watched: the boundary

| May be logged | Never |
|---|---|
| Each call into it from the game: the address, the registers, flags and stack, and memory that the game passed | A trace of the instructions that run inside it: an address and an opcode at each step inside its ROM is a disassembly by another name |
| What comes back: the registers, flags and stack, and where it returns to | Reads of its ROM by itself, and the bytes that it fetches |
| What it writes to RAM, video and sound memory and the I/O ports, and when | Its bytes, in any form, in a repository, an issue, a pull request, a comment or a log that is published |
| What it reads of the game's memory, the hardware and its own RAM variables | Pictures of its own screens, font or logo in anything that is published |
| How long each call takes, and when interrupts come | |
| The picture, the sound and the memory at each frame, and savestates of either side | |

A tool that watches it stops logging instructions when the CPU goes into its ROM, and
starts again when the CPU comes back out: it logs the call, what the original writes and reads
out there, and the return.

**Code that it copies to RAM and runs there is its program too,** as much as its ROM: a part
that it gives another processor (the Mega CD's sub CPU runs its part from PRG RAM), routines or
jumps that it writes to the console's RAM. A tool treats that place as the ROM: no instruction
inside it is logged, its reads there only hide values, and what it holds is never compared or
shown. Where the game later puts its own code or jumps in such a place, that is the game's again.

**What it writes out of its own ROM is seen and heard, never read.** A font, a logo,
graphics, sound, music, text, and code that it copies to RAM: the log of its writes says where
these go, how many bytes, in what layout and when, and not what they are. What a player sees
and hears is its output like any other, and is watched like any other: a font can be drawn from
good pictures of the screen, and a sound or a tune rebuilt from listening to what the sound chip
plays, by tools of ours that say how. That is not taking its bytes, even where the result comes
out the same, as a tone of one pitch can be made only one way. odemu's sounds and tunes are made
so (`odemu-dev notes`, `tools/sound-area.py`). Code is never rebuilt, from its output or
otherwise, and a logo or a title screen of the maker's is ours instead (cvemu draws its own
font, in the same cells).

**Bytes of it that games read as data.** A game can read a pointer, a port number, a version
or a table of addresses out of the BIOS. A small value that a game is shown to depend on can
be in the replacement, at the same address, when an owner allows it. The record names the
game and the read. Never code, content or a large table taken this way: content comes from what
is seen and heard, as above. Where a game needs more (Boulder
Dash sums OS7's own bytes for its randomness), it stays a difference, in `docs/status.md`.

**Logs, savestates and dumps of a run with the original stay on the developer's machine.**
They can hold its bytes. What is published is what was found, in words and in our code.

## The developer switch

- **forge does the watching:** [`forge-firmware`](https://github.com/emuforge/forge/tree/main/crates/forge-firmware)
  compares each call, hides the original's bytes and follows what matters to the game. An
  emulator implements its `Watched` for its console (the CPU's registers, how a call from the game
  is told and where it returns, the memories to compare, the original's data reads, our program)
  and adds a `compare` command. cvemu's `apps/cvemu-dev/src/compare.rs` is an example.
- **A Cargo feature of the developer program only** (`firmware`, in `cvemu-dev`, `mdemu-dev`
  and so on), off by default, with `--firmware PATH`. Never in the app, the lab, the
  standard build, CI or anything published. A measured run refuses to start with it, as
  every developer switch does ([standard build](commandments.md#the-standard-build)).
- It loads the file in place of our replacement and changes nothing else. It holds no
  bytes and no knowledge of the original. Only the hashes of the known good dumps, which are
  facts, are in the repository.
- `docs/development.md` says how to build and use it, and that results never come from it.

## Find the difference, then loop

The tools are built around fast loops. They go into the emulator's repository (forge's
`tools/` when they know no console) with their documentation, as soon as they first help.

**The loop runs on its own.** Watch how the original answers each call, find where ours does
not, fill the gap, and run the whole library again: that is the work, and it needs nobody's word
at each turn. A whole library through the developer program, with ours and with the original,
takes seconds to a minute or two on a modern machine, as the games run far faster than real
time: run it after every change and compare it with the run before. These runs are not the lab's
sweeps; publishing results is, and needs an owner's word as always. Stop to ask only for a
decision that is an owner's: a new kind of source, a byte allowed by address, a change to these
rules.

1. **Reproduce.** A savestate a little before the trouble, from either side, and the same
   input after it. A state taken with the original running, then run on with ours, puts
   one call of ours to the test in the original's own setting.
2. **Diff at the boundary, one call at a time.** Let the original run the game, and at each call
   from the game, copy the console and run the same call with ours from the same state
   (`forge-firmware`). Each of our routines is then tested in the original's setting,
   and one difference does not hide all those after it. Hide every value that equals a byte that
   the call read of the original's ROM, and tell a call that read many of them only as where and how
   much it wrote. Leave out the stack below the game's: it holds the original's return addresses.
3. **Ask what matters to the game.** Most differences in registers and in time change nothing.
   Put only our registers, then our RAM too, into the original's state after the call, with the
   time the same, and follow both for a second: what still differs is what to fix. (Following
   our own run instead finds that everything differs, as the time alone moves the game.) Over a
   whole library, forge's `tools/firmware.py` ranks the routines by how many games they change,
   beside an earlier run.
4. **Try.** Several versions of that call from one build, side by side, each scored by the
   diff against the original, and not only by pictures. Many in parallel, from the same
   state. A version that matches stays when other games still run.
5. **Check across games,** as [porting](porting.md#what-the-console-itself-runs) says: the
   affected ones and a random sample. Then commit, one finding at a time.

## Post-boot state, discs and async calls

Lessons from replacing the Dreamcast BIOS and disc loader in `dcemu` that apply
to other consoles with HLE bootloaders:

- **Leave post-IPL hardware registers set up as the boot screen does.** Games
  that boot directly without re-initializing every peripheral still rely on
  state the boot ROM and license screen configured. In `dcemu`, titles depended
  on `TMU0` already counting, `DMAOR` enabling DMA, `PCTRA` carrying valid
  cable pins, `AICA` holding default register values, and PowerVR2 `FB_R_SOF1`,
  `FB_R_SOF2`, `FB_R_CTRL`, and `FB_R_SIZE` pointing at the post-IPL 640x480
  `RGB0888` framebuffer at `VRAM 0x0020_0000` (without which 19 Datel releases
  drew full menus into VRAM while scanout showed black from `0x0000_0000`).
- **Default non-VGA and PAL auto-cable detection to Composite, not RGB-SCART.**
  When a disc header does not declare VGA support or targets PAL, falling back
  to Composite avoids NTSC/USA games that reject RGB-SCART pin states while
  preserving PAL 50/60 Hz video-mode handling.
- **Place bootstrap stack (`SP`) and vector base (`VBR`) below the bootstrap
  image.** When executing a disc's own early bootstrap code (such as `IP.BIN`
  Bootstrap 1), initialize `SP` and `VBR` cleanly outside the bootstrap's code
  and data range so early calls and interrupts do not overwrite it.
- **Handle ISO 9660 dual-endian records and multi-session pre-gaps cleanly.**
  Follow ECMA-119 big-endian extent and size fields alongside little-endian
  ones (some unlicensed releases such as Datel discs place decoy `.TXT` files
  in the little-endian fields and the real boot binary in the big-endian
  fields), and detect Data/Data multi-session pre-gaps rather than assuming
  fixed session LBA offsets.
- **Seed persistent flash/NVRAM partitions with valid clean-room defaults.**
  Games can inspect non-volatile system info or play logs (such as Dreamcast's
  FlashROM `PlayLog` blocks) on boot; seed valid structural defaults and
  checksums instead of leaving flash all-`0xFF` or all-zero.
- **Defer asynchronous HLE read transfers from enqueue to the server pump.**
  When an API splits request submission from execution (such as `GDC_REQ_CMD`
  followed by `GDC_EXEC_SERVER`), do not copy sectors into guest RAM inside the
  enqueue call. Games may write completion sentinels into the target buffer
  after enqueueing and poll for the firmware to overwrite them (`Rush Rush
  Rally Racing` writes `0x55AAAAAA` to the end of every target sector right
  after `GDC_REQ_CMD`, corrupting its own data if the read already ran).
- **Do not fill unused HLE ROM space with a non-zero pattern.** Filling whole
  unused ROM ranges with a non-zero opcode such as `NOP` (`0x0009_0009`) turns
  benign NULL-pointer dereferences (`*(0 + offset)`) into non-NULL pointers
  passed to `free()` or followed back into ROM, causing heap corruption or
  infinite loops (`Non Casual Encounter` in `dcemu`). Keep `0x0000_0000` and
  unused ranges zeroed, placing only the minimal documented values at the
  specific addresses games read.

## The record

**The replacement is source:** assembly or Rust in the repository, built by its tools,
commented, in pieces that grow one call or one behaviour at a time. No blob of bytes, and no
generated table without its generator.

**Every change says what was seen.** Its comment, its commit and
`docs/hw/<its name>.md` say:

- what the routine does, as found;
- **how it was found:** the game, the state or moment, the command that shows it, and what
  differed before the change and is the same after;
- what is still a guess, and which game would show it;
- which games were run after it.

Someone with their own dump can repeat each step with the repository's own tools. A pull
request lays this out in its text, and says how agents were used.

## Review

Nobody here can police how others worked. What we can do is ask that each change shows how
it was found, and not take what does not. A reviewer, agent or person, asks whether
the record is plausible, and repeats some of it when they have their own dump:

- **Does each change have a finding behind it** that the repository's tools could make? One
  call at a time, with its game and its diff?
- **Bytes with no source**, or a large table: "the PIF for the N64, generated from gameplay"
  as a Rust array is not taken. Watching the boundary does not give a program's bytes.
- **Whole routines at once with no record,** above all ones that no game is shown to need.
- **What only the original's code would give:** its routines' internal names, the same
  unused bytes or quirks that no game depends on, its order of instructions, content that
  looks like its font or logo.

When the record cannot be given, the change is not merged. Say what is missing, kindly; the
author can bring the findings.

## Credit

`ATTRIBUTION.md` and the page in `docs/hw/` say what the replacement rests on: the
documents, the games, guesses from training, and whether the original was watched at its
boundary, from developers' own dumps. They say that it was never disassembled, that none of
its bytes are in the repository but the values an owner allowed (each listed), and what that
cannot rule out.

## Why this is allowed, and where it stops

This is not legal advice. Facts, methods and interfaces are not protected by copyright:
addresses, what is passed and returned, timing, formats. Code and content are. Watching a
program that one lawfully has while it runs, to find out what it does, is widely allowed (in
the EU by the Software Directive, art. 5(3), which no contract can take away). We copy none of
its expression, and the code is our own.

**Not covered:** firmware that is encrypted or locked, where getting it or running it means
breaking a protection (in the US, the DMCA's §1201 is its own question). That is not done
until an owner decides it for that console.
