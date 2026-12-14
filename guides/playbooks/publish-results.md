# Publish results

Wait until the sweep has ended: a game that is still running looks like a crash.

1. **Note what was seen, before packing.** For each run that responds, look at its `control.jpg` in
   `.harness/lab/EMULATOR/COMMIT/`. When it is of the game, and the lab measured that the
   directions did it, list the run as in game. List a game as playable when a movie ran it to an ending
   that was seen. Put it all in one file outside of every repository, and run
   `./harness vouch EMULATOR FILE --by agent` (`person` when a person looked). The lab's `help` has
   the format, and it refuses what has no evidence. **When in doubt, leave a run out.** This
   is for labs of stepped consoles. xbemu's lab has its own way, for a session that was driven.
   Then `./harness pack EMULATOR` writes a new folder with `<batch>.json` and `<batch>.tar`.
2. **Look at every picture** in the tar. None may show a person's name or
   anything else private, or content that must not be shown. For a real
   retail game for adults, set `"pictures": false` in `titles.json` and pack
   again. A game that [does not belong](../rules.md#games), such as a
   pornographic one, must not be in the batch: leave it out, run the batch
   again and pack that. If something is unlawful or harmful, stop, publish
   nothing and tell the owners in private.
3. Look at the JSON: the commit, the host and the outcomes. Run a game again if
   its result is a surprise.
4. Add the games that `titles.json` lacks, in the order of their ids. Then bring `known` (what
   is known to be wrong with a title) up to date. List only what somebody saw in this build, and
   take out what is fixed. A pack has two pictures of a release, so look at all that the lab
   kept, and run a game for longer when they do not show it. An old list can be wrong.
5. Copy `<batch>.json` to `results/` and check the database:
   `cargo run --manifest-path repos/forge/Cargo.toml --bin forge -- check repos/EMULATOR-compatibility`
   **It names the newest batch, and that has to be the new one.** Use a fresh build of
   forge's `main`, as an old one can refuse what is right.
6. Show the person what will be public: the games, the pictures, the kind of
   machine, and their GitHub name on the commit.
   - **Members and owners:** `gh release create BATCH BATCH.tar -R
     emuforge/EMULATOR-compatibility --title BATCH --notes "Pictures for
     results/BATCH.json"`, then send the JSON as your role does. The release
     comes first, because publishing the pictures needs it.
   - **Contributors:** make the same release in your fork of the database, and
     change `media.url` in the JSON to its file. The SHA-256 stays the same.
     Then open a pull request. A member moves the file before merging.
7. When it is on main, the database's `media.yml` updates its Pages pictures and automatically
   dispatches `publish.yml` in `hub` (which in turn dispatches `emuforge.github.io` if emulator
   metadata changed). The site's pages of games read the hub in the browser, so they show new
   results as soon as `hub` finishes. If the publish app secrets are not configured, a member runs
   `gh workflow run publish.yml -R emuforge/hub` (and `emuforge/emuforge.github.io` for a new
   emulator or doc changes) by hand rather than waiting on the hourly fallback timer.
8. **Read what is live, and not only that the runs ended well:**
   - In `emuforge.org/hub/api/v1/emulators.json`, `commit` is the commit of the new batch. `broke`
     says how many titles may have broken.
   - Look at **each** title that may have broken (`broke` in
     `emuforge.org/hub/api/v1/EMULATOR/titles.json`), and compare its results. When one got better
     and not worse, something is wrong with how results are read. Find that, and fix it.
   - Some pages of games that changed have the new results first, their pictures and their known
     problems. Games that are not in this batch still have theirs.
   - If something is missing, look at the database's workflows.

   Only then are the results live. Say so after this, and not before.
9. **Read the emulator's `docs/overview.md`.** Change it when these results are much better or worse than what
   it says, or make a number on it old ([how](../documentation.md#the-overview)). After a full sweep, always
   read it all. The numbers under "Compatibility" on that page change by themselves. If you update
   `docs/overview.md` (or any other page in `docs/`), pushing to `main` triggers the site rebuild
   automatically once `CI` and `Report` succeed (or run `gh workflow run publish.yml -R emuforge/emuforge.github.io`
   by hand if the publish app secrets are unset).
10. **Clean up local sweep files:** once the new batch is live on `emuforge.org`, run
    `./harness clean EMULATOR --yes` to remove the published `.harness/lab/EMULATOR/COMMIT/`
    sweep folder, the packed `.harness/batches/` archive and stale build outputs.

**What a batch found is never edited.** A newer one replaces what is shown. A batch says when it
was made (`date` and `time`, UTC), and only that puts batches in order. When a new format needs
something that published batches lack, forge has a command that adds it (`forge upgrade`), and a commit of
its own has only that. **Do not run games again, or pack a batch again, only to change how it is
shown:** [fix what shows it](../rules.md#when-our-own-process-is-wrong).
