---
name: new-emulator
description: Start an emuforge emulator for another console (NES, SNES and so on): survey, license, options Q&A, attribution, a port to Rust or our own implementation from scratch, launch. Use before any work on a new emulator, as the license and options come before the code.
---

Run `./harness whoami` if the role is not known yet, and read the guide it
names. Then read `guides/playbooks/new-emulator.md` and follow it. `guides/rules.md`
holds throughout.

In Step 2, alongside the base and license survey and before building the emulator,
run an **options survey and Q&A**: research the documented configuration options of
both the popular RetroArch (libretro) core(s) and leading standalone emulator(s)
for the console, group candidate options into Core / Base (hardware-authentic),
Default-Built Extras and Optional Extras across Standalone, Libretro and
WebAssembly targets, and run a Q&A round with the owner to lock down where each
option sits.
