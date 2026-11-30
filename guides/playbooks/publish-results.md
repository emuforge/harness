# Publish results

Wait until the sweep has ended: a game that is still running looks like a crash.

1. `./harness pack EMULATOR` writes a new folder with `<batch>.json` and
   `<batch>.tar`.
2. **Look at every picture** in the tar. None may show a person's name or
   anything else private, or content that must not be shown. For a real
   retail game for adults, set `"pictures": false` in `titles.json` and pack
   again. A game that [does not belong](../rules.md#games), such as a
   pornographic one, must not be in the batch: leave it out, run the batch
   again and pack that. If something is unlawful or harmful, stop, publish
   nothing and tell the owners in private.
3. Look at the JSON: the commit, the host and the outcomes. Run a game again if
   its result is a surprise.
4. Add the games that `titles.json` lacks, in the order of their ids.
5. Copy `<batch>.json` to `results/` and check the database:
   `cargo run --manifest-path repos/forge/Cargo.toml --bin forge -- check repos/EMULATOR-compatibility`
6. Show the person what will be public: the games, the pictures, the kind of
   machine, and their GitHub name on the commit.
   - **Members and owners:** `gh release create BATCH BATCH.tar -R
     emuforge/EMULATOR-compatibility --title BATCH --notes "Pictures for
     results/BATCH.json"`, then send the JSON as your role does. The release
     comes first, because publishing the pictures needs it.
   - **Contributors:** make the same release in your fork of the database, and
     change `media.url` in the JSON to its file. The SHA-256 stays the same.
     Then open a pull request. A member moves the file before merging.
7. When it is on main, a member runs `publish.yml` in `hub`, and in
   `emuforge.github.io` once that has ended. Both also run on a schedule, which
   GitHub can start hours late, so do not leave it to that. Check that the site
   lists the games and has their pictures. If not, look at the database's
   workflows and at `emuforge.org/hub/api/v1/emulators.json`.

A batch is never edited. A newer one replaces what is shown.
