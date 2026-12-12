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

1. **Make sure `main` is green.** Look at `./harness status` or GitHub Actions for the
   target repository. Do not tag a commit whose `main` CI run failed or is still running.
2. **Prepare release notes (optional).** Write a short Markdown file (highlights, notable
   fixes, docs links) if you want custom release notes. The notes become the annotated tag's
   message, which CI uses as the GitHub Release body (with the CI report appended below it).
   Without `--notes`, `./harness release` writes a short default note naming the commit.
3. **Run the preflight check (dry run):**
   ```
   ./harness release TARGET VERSION [--commit SHA] [--notes FILE]
   ```
   `TARGET` is an emulator id (such as `nesemu` or `xbemu`) or `frontend`. This checks that:
   - the commit is on `origin/main` (never an unpushed local commit or side branch),
   - the tag does not already exist locally or on GitHub (published versions are never overwritten),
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
6. **Watch CI and verify the rollout.** Pushing the tag runs the full pipeline automatically:
   - `CI` builds, smoke-tests, signs (Android keystore), attests provenance, and publishes the
     GitHub Release with clean filenames and `SHA256SUMS`.
   - `Report` (`build-report.yml`) retries runner-starved jobs automatically if needed, attaches
     `ci-report.json` and the CI summary table to the release notes, posts a bright green (or
     bright red on failure) message to Discord, and dispatches both `hub` (`/hub/api/v1/manifest.json`)
     and `emuforge.github.io` (the website's Stable downloads).
   - Once `CI`, `Report`, `hub`, and `emuforge.github.io` finish, verify the release on GitHub
     and the Stable button on [emuforge.org](https://emuforge.org).
