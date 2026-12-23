# Cut a stable release

Version tags are how emuforge cuts stable releases (and tagged pre-releases) for any
emulator or for `frontend`. Every commit to `main` already produces a nightly pre-release;
a stable release is a deliberate milestone that an owner chooses when to cut.

Never create a stable GitHub Release by hand with `gh release create` and copied nightly
files: that bypasses CI provenance attestation, keeps commit SHAs in filenames, skips
`report.yml` (so Discord never hears of it), and leaves the hub manifest and website stale.

## Version tags and asset names

- **Stable versions** use bare semver (`0.0.2`, `0.1.0`, `1.0.0`) or `v`-prefixed semver
  (`v0.1.0`). CI publishes them with `prerelease: false` and `make_latest: true`, titled
  `<id> <version>` (or `emuforge <version>` for `frontend`).
- **Clean filenames for stable releases:** stable assets omit the commit SHA and version
  number (for example `nesemu-x86_64-linux-glibc.AppImage`, `nesemu-x86_64-windows.zip`,
  `nesemu-x86_64-linux-libretro.zip`, `nesemu-wasm32.zip`, `emuforge-arm64-android.apk`).
  That keeps GitHub's `/releases/latest/download/<file>` URLs constant across releases for
  downstream packagers and scripts, while `--version` inside each binary still reports the
  exact tag (for example `0.0.2`).
- **What a player downloads has no debug information.** forge's `release/split-debug.sh` strips
  each Linux program and library, and the AppImage is zstd in 1 MiB blocks; Windows keeps its
  debug information in PDBs that are not packaged. The debug files are not release assets: CI
  keeps them as the run's `debug-*` artifacts (14 days for a nightly, 90 for a version tag), and
  `build-linux.sh` leaves them in `target/release-linux*/debug/`. Unpacked beside the program
  (`<prefix>-<arch>-linux-<libc>-debug.tar.xz` has the package's folder), `gdb` and `addr2line`
  read a crash's addresses from them.
- **Tagged pre-releases** include a hyphen suffix (`0.1.0-rc.1`, `v1.0.0-beta.1`). CI
  publishes them with `prerelease: true` and `make_latest: false`, with `<id>-<tag>-...`
  filenames.
- **Nightlies** (each push to `main`) stay `prerelease: true`, `make_latest: false`, tagged
  by the 7-character commit SHA with `<id>-<sha>-...` filenames.

## Who can cut a release

Anyone can prepare release notes and run the dry-run preflight check. Only an **owner**
(`cut_releases` in `policy.json`) pushes a version tag, and an agent always shows the
preflight output and asks the owner before passing `--yes` ([owner](../roles/owner.md)).

## Steps

1. **Update `docs/releases.md` (and verify docs) on `main` first.** Add a `## <VERSION>` section
   at the top of `docs/releases.md` (listed in `docs/SUMMARY.md`) describing the release accurately
   from the codebase: milestone status (e.g. alpha baseline for `0.1.0`), supported formats,
   published platforms/artifacts, implemented hardware and features, notable changes, known
   limitations, and links to the emulator's docs and compatibility database (never game
   compatibility counts or titles; see [Documentation](../documentation.md#release-notes)). Make
   sure `docs/using.md`, `docs/status.md`, `docs/features.md`, `docs/releasing.md`, and
   `docs/savestates.md` match the code, run `tools/check.sh`, and push to `main`.
   For `frontend` (which does not use `forge-docs`), keep release notes in `docs/releases.md` or
   `CHANGELOG.md` using the same `## <VERSION>` heading format, and run `./harness sync-titles`
   before releasing so `repos/frontend/assets/titles/` matches every emulator's latest
   `apps/<id>-lab/games.tsv` and `cabemu/apps/cabemu-lab/not-listed.tsv` (preflight checks this
   automatically).
2. **Make sure `main` is green.** Look at `./harness status` or GitHub Actions for the
   target repository. Do not tag a commit whose `main` CI run failed or is still running.
3. **Run the preflight check (dry run):**
   ```
   ./harness release TARGET VERSION [--commit SHA] [--notes FILE]
   ```
   `TARGET` is an emulator id (such as `nesemu` or `xbemu`) or `frontend`. By default,
   `./harness release` reads the matching `## <VERSION>` section from `docs/releases.md` (or
   `CHANGELOG.md` if `docs/releases.md` does not exist) at the target commit and uses it as the
   annotated tag message, which CI publishes as the GitHub Release body (with the CI report
   appended below it). If neither a matching section nor `--notes FILE` is present, preflight
   refuses to continue. This checks that:
   - the commit is on `origin/main` (never an unpushed local commit or side branch),
   - the tag does not already exist locally or on GitHub (published versions are never overwritten),
   - release notes exist for `VERSION` in `docs/releases.md` (or `CHANGELOG.md` / `--notes FILE`),
   - the commit's `.github/workflows/ci.yml` (or `ci.yaml`) has a `tags:` trigger under `push:`,
   - `.github/workflows/report.yml` (or `report.yaml`) is present for Discord and hub/site updates,
   - `CI` on `main` passed for that commit and no build is mid-flight.
4. **Show the preflight output to the owner and confirm.** Wait for their go-ahead before
   tagging, as a version tag cannot be taken back.
5. **Tag and push (owners):**
   ```
   ./harness release TARGET VERSION [--commit SHA] [--notes FILE] --yes
   ```
   This creates the annotated tag and pushes `refs/tags/<VERSION>` to `origin`.
   **To build once,** leave out the push to `main` in step 1 and step 2 and give `--with-main`:
   `./harness release` runs the repository's `tools/check.sh` automatically (including Android
   cross-compilation checks for `frontend` when the NDK and `cargo-ndk` are installed) before
   sending `main` and the tag up in one push. CI on `main` then only runs the tests, finds the
   tag, and leaves the packages to it. There is no nightly of that commit, so the hub gives the
   stable release to players on Nightly too.
   Never put `[skip ci]` in the commit: GitHub skips the tag's build as well.
   **For many at once,** send at most five together, as five macOS jobs run at a time, and push nothing
   to forge until the last is built: they all use its workflows.
6. **Watch CI and verify the rollout.** Pushing the tag runs the full pipeline automatically:
   - `CI` builds, smoke-tests, signs (Android keystore), attests provenance, and publishes the
     GitHub Release with clean filenames and `SHA256SUMS`.
   - `Report` (`build-report.yml`) retries runner-starved jobs automatically if needed, attaches
     `ci-report.json` and the CI summary table to the release notes, posts a bright green (or
     bright red on failure) message to Discord, and dispatches both `hub` (`/hub/api/v1/manifest.json`)
     and `emuforge.github.io` (the website's Stable downloads).
   - Once `CI`, `Report`, `hub`, and `emuforge.github.io` finish, verify the release on GitHub
     and the Stable button on [emuforge.org](https://emuforge.org).
