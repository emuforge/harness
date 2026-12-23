# Start an emulator

Anyone can propose and build one. Only an owner makes its repositories. Read
[the commandments](../commandments.md), [porting](../porting.md) and the
[spec](../spec.md) first.

**There are two ways: a port of a base, or
[our own implementation from scratch](../from-scratch.md).** An owner decides which,
after the survey. The steps are the same for both. Where they name a base, its license or
porting, from scratch has what applies instead.

1. **Does emuforge have one already?** `./harness status`, and the issues with `new
   emulator` (`gh search issues --owner emuforge --label "new emulator"`). If
   somebody has started, join them.
2. **Survey, license and options** (porting, steps 1 to 3). Show the person the
   candidates, what each license allows, and the one you would choose, or why you would
   write it from scratch. One from scratch can have
   [a part that is ported](../from-scratch.md#a-part-that-is-ported), when the survey shows why. **They choose,** and its license too: MPL-2.0 is for one from scratch or a port of a base under a permissive license ([porting](../porting.md#2-the-license-before-any-code)). Do not write any emulator code before that.
   - **Options survey and Q&A:** alongside the base and license survey, before building the
     emulator, research the documented configuration options of both the popular RetroArch
     (libretro) core(s) and leading standalone emulator(s) for the console. Group candidate
     options into **Core / Base** (hardware-authentic), **Default-Built Extras** and
     **Optional Extras**, considering Standalone, Libretro and WebAssembly targets
     ([commandments](../commandments.md#the-base), [extras](../commandments.md#extras)).
     Run a Q&A round with the owner to lock down where each option sits before building the
     emulator.
   - Ask what else is open as choices, each with a recommendation, and ask **whether they
     have the console, and how it could run test programs:** that decides what can be
     measured. When a decision changes, change the agents' rules in the same step. The
     base's project is not contacted, before or after
     ([rules](../rules.md#projects-we-port-from)).
3. **Propose it** in `emuforge/harness` with the "New emulator" form: the
   console, the base with its license and commit, what would come first, and
   who will work on it. An owner can go on without one, but writes down the
   same things in the emulator's repository.
4. **Its name** is a short form of the console's and `emu`, as in `xbemu` and
   `nesemu`, so that it is known as an emuforge emulator. Projects elsewhere can
   have the same name, but no other emulator here can. It has only lower-case
   letters and digits, and an owner decides. After the launch it is in every
   address and cannot change.
5. `./harness new ID SYSTEM "Console name" [LICENSE]` starts `repos/ID` and its database. For one under
   MPL-2.0, give that as LICENSE. For a port, name the base's license beside it in
   `Cargo.toml` and `ATTRIBUTION.md` (as `MPL-2.0 AND MIT`).
   Nothing is sent. Fill in `ATTRIBUTION.md`, `docs/features.md`,
   `ROADMAP.md` and what is known for `docs/overview.md`
   ([its page on the site](../documentation.md#the-overview)), and **make the first commit
   before writing any emulator code**.
6. **Build it** (porting, steps 4 to 6), with the base as the test. From scratch, build and
   test it as [its page](../from-scratch.md#how-it-is-built) says, and then go through porting's step 6.
   - **Commit each milestone as it is built, and never bundle the whole emulator into one commit at launch.**
     Git history shows how the emulator was created, makes from-scratch provenance and BIOS/firmware
     observations auditable, and lets `git bisect` find regressions later. Commit each stage once it
     builds and its tests pass; do not squash these commits before launch:
     1. scaffold, license, `ATTRIBUTION.md`, `docs/features.md`, `ROADMAP.md` and `docs/overview.md` (step 5);
     2. CPU / shared chips (and any shared chip additions in `forge`) and bus/timing interfaces, with tests;
     3. each major hardware subsystem (cartridge/disc formats, video, sound, input, special chips) with its `docs/hw/` page;
     4. built-in BIOS, boot ROM or firmware replacement (each step stating what was seen);
     5. front ends and tools (standalone app, libretro, WebAssembly, `-dev`, `-lab`, logo, packages and CI);
     6. playtest fixes, remaining documentation (`docs/architecture.md`, `docs/how-it-was-made.md`, `docs/status.md`)
        and each optimization pass (with its measurements).
   - Set what identifies a title before the first results (spec, "The lab").
   - **When the console runs a program of its own,** give the developer program the `firmware`
     feature with forge's `forge-firmware` early, so that the replacement is compared with the
     original from its first routines ([firmware](../firmware.md#the-developer-switch)).
   - For a deterministic console, movies come early: they are how you know that
     the port is right ([movie-tests](movie-tests.md)).
   - The first lab after xbemu's moves the shared parts into forge
     ([change-shared](change-shared.md)).
   - The game list on the site is one page. With nesemu's 2,038 titles, it was 95 KB compressed
     and loaded in 0.2 seconds (2026-12-01). Measure it before adding a console with many more.
   - **Write its documentation with its code,** and not at the end: `docs/architecture.md` and a page in
     `docs/hw/` for each part of the console (including a dedicated page for any built-in BIOS,
     boot ROM or firmware replacement; [what is in them](../documentation.md#how-the-system-is-explained)).
     Each part is done when its page is too. Write `docs/performance.md` when you optimize the core.
   - **When written from scratch** (or replacing a console's BIOS or firmware), write
     `docs/how-it-was-made.md` and list it in `docs/SUMMARY.md` and `docs/README.md`
     ([what is in it](../documentation.md#how-it-was-made)).
   - Make its logo as [logos](../logos.md) says. An owner chooses it.
   - Make its brand-free controller SVG and button/axis layout in `assets/controller/` as
     [controllers](../controllers.md) says, matching `Emulator::buttons` and `Console::axes`.
   - Export `forge-c` v0.2 with embedded `Assets` (controller SVG, layout TOML, icon PNG,
     and canonical `identify` matching the lab): dual-export in `apps/<id>-libretro` for
     stepped cores, or `apps/<id>-core` for live (`Pace::Own`) cores. See
     `forge/crates/forge-c/INTEGRATION.md`.
   - Make sure it streams from emuserver: its picture at its own size with its shape, and a GPU
     core's frame as a dmabuf where the host takes one ([streaming](../frontends.md#streaming-from-emuserver)),
     checked with `emuserver-session --frames` and in a browser.
   - Register the new system in `emuforge/frontend` (`CATALOG` in `src/cores.rs`, folder
     aliases in `src/folder_names.rs`, offline title list in `src/titles.rs` via
     `./harness sync-titles`, and settings categorization in `src/core_settings.rs`) so
     players get automatic core downloads, instant offline name matching and manual
     identification, categorized in-game menus, and scoped interactive controller setup out
     of the box.
7. **Launch it** when it builds, its checks pass, it has its logo, `README.md` keeps the template's
   structure (logo, description, links to docs, compatibility and the harness, credits and own-games
   note, and license), `ATTRIBUTION.md` is complete, `docs/overview.md` says what it is, where it
   comes from and what we added, its documentation
   [explains its system](../documentation.md#how-the-system-is-explained) (including
   `docs/how-it-was-made.md` when written from scratch), its git history tracks how it was built
   (not a single commit), and it runs something. It need not be
   finished: `docs/status.md` says what works, and which commandments it does not keep yet. Run
   `./harness launch ID` to check both repositories locally first. Owners:
   `./harness launch ID --yes`. Others: keep it in public repositories of your own, link them in the
   proposal, and ask an owner.
   - **Before:** compare it with what `./harness new` makes now, as the templates may
     have changed since it was started (its workflows above all). Audit `docs/` against
     [documentation](../documentation.md): `docs/status.md` has hardware/app/commandments/guesses
     and no game-result tables; `docs/development.md` documents only flags, Cargo features and
     commands that actually exist; `docs/hw/` has dedicated pages for each subsystem (including
     any BIOS/boot replacement); `docs/performance.md` is present if optimized; and
     `docs/how-it-was-made.md` is complete when written from scratch. Its CI
     has [the jobs that all emulators have](../spec.md#the-repository), with the release (`ci.yml` has
     it as a comment at first). Make its packages and start them, with forge's `release/`.
     A stepped core has `apps/<id>-libretro` dual-exporting both `forge_libretro::export!`
     and `forge_c::export!`, so that its release publishes it for both `emuforge/frontend`
     (and any `forge-c` front end) and libretro; check it with `forge-libretro-check` and
     verify `emuforge_*` exports. A live core has `apps/<id>-core` exporting `forge_c::export!`.
   - **The launch** makes both repositories, with what they are, their page on the
     site and the labels. `about` in the database's `emulator.json` is what the
     emulator's says.
     It first checks the database as the hub does, as **one that is not valid stops the hub
     for all emulators.** Keep `about` short: snesemu's first one had 122 letters, which was too long.
   - **After (verify it is live on `emuforge.org`):** Once the launch push succeeds, the database's
     `media.yml` dispatches `hub`, which detects the new emulator in `emulators.json` and
     dispatches `emuforge.github.io` automatically (and the emulator's `Report` workflow dispatches
     the site again once its first `CI` / Nightly release succeeds). If the publish app secrets are
     not configured, trigger `gh workflow run publish.yml -R emuforge/hub` followed by
     `gh workflow run publish.yml -R emuforge/emuforge.github.io` by hand. Then verify live:
     `https://emuforge.org/` lists the new emulator, and `/emulators/<id>/`,
     `/emulators/<id>/compatibility/`, and `/emulators/<id>/docs/` all return `200 OK` (with
     Nightly pointing to the first build once released, and Stable grey).
