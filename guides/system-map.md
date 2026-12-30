# How it fits together

```
 your games ──> an emulator's lab (your machine; no workflow runs a commercial game)
                      │ pack
       ┌──────────────┴───────────────┐
   pictures                        results
       │                              │
 a release of <emulator>-compatibility │ a commit or pull request there
       └──────────────┬───────────────┘
        its workflow: check, and show the newest pictures on its Pages
                      │
                     hub, on a timer: one API of every database, documented at emuforge.org/hub/
                      │
           the site's pages of games read it in the browser
```

| Repository | What | Address |
|---|---|---|
| `harness` | this: how to work here | |
| `forge` | the formats and their checks, a lab's shared parts, the workflows databases call | |
| `hub` | finds the databases and makes one API | `emuforge.org/hub/` |
| `emuforge.github.io` | the site | `emuforge.org/` |
| `frontend` | the emuforge app, every core in one front end | `emuforge.org/frontend/` |
| `emuserver` | a server of your own games: in a browser, streamed from the server, or paired with the app | `emuforge.org/server/` |
| `wasmemu` | embeddable WebAssembly player, static packager, and `stable`/`nightly` core channels for websites and web apps | `emuforge.org/web/`, `wasmemu.emuforge.org` |
| `homebrew` | free games for checks, the demo and the pictures | |
| `selkies` (selkies-project) | the streaming emuserver links; its session takes it from Selkies' repository at the commit `session/Cargo.toml` pins, and nothing of it is kept in `repos/` | `selkies.io` |
| `.github` | the issue forms, the pull request template, how to contribute: for every repository without its own | |
| `<emulator>` | an emulator, its lab, and its documentation's Markdown, which the site makes pages of | `emuforge.org/emulators/<emulator>/docs/` |
| `<emulator>-compatibility` | `emulator.json`, `titles.json`, `results/`; pictures in releases | `emuforge.org/<emulator>-compatibility/` |

- **The site also reads each emulator's repository** when it is built: its logo, its
  `docs/` with the words of its own page ([documentation](documentation.md)), and its
  releases, for the [Nightly and Stable](documentation.md#nightly-and-stable) buttons.
- **Nothing lists the emulators.** The hub, the site and this harness find a
  public `<emulator>-compatibility` repository with an `emulator.json`.
- **Git holds text.** Releases keep every picture, and Pages has the newest. A
  browser cannot fetch a release's files.
- **Everything after the databases can be made again.** When something looks
  wrong, look at the database first, then run the workflow again.
- **Changes trigger the hub and site directly, with an hourly timer as a safety net.** A
  repository's own `GITHUB_TOKEN` cannot dispatch another repository's workflow, and GitHub drops
  most scheduled runs on public repositories (leaving 8 to 14 hour gaps even on a 15-minute cron).
  Instead, a minimal-scope organisation GitHub App (`EMUFORGE_PUBLISH_APP_ID` and
  `EMUFORGE_PUBLISH_APP_KEY`, granted only `Actions: write` on `hub` and `emuforge.github.io`)
  dispatches `publish.yml` automatically:
  - After a database's `media.yml` publishes new pictures to Pages, it dispatches `hub`.
  - After `hub` publishes, if any emulator's metadata (`emulator.json`) was added or changed, `hub`
    dispatches `emuforge.github.io`.
  - After an emulator's or `frontend`'s `CI` succeeds on a push to `main` (or a version tag), its
    `report.yml` dispatches `hub` (to refresh `/hub/api/v1/manifest.json`), `wasmemu` (to refresh
    the `stable` and `nightly` WebAssembly channels, syncing `forge`'s JS runtime and `frontend`'s
    16-locale i18n catalog automatically), and `emuforge.github.io` so new Nightly/Stable builds,
    docs, logos, and in-browser demos go live right away. New emulators with `apps/<id>-wasm`
    roll uphill into `wasmemu` and `emuforge.org` automatically with zero manual edits in either
    repository.
  Both `hub` and `emuforge.github.io` coalesce burst dispatches at the workflow level
  (`concurrency: publish`, `cancel-in-progress: false`) and keep an hourly schedule as a fallback.
  Without those secrets nothing is dispatched and nothing fails; a member can always run
  `publish.yml` by hand.
- **What games do is on the site as soon as the hub has it.** The site's pages of games read the
  hub's API in the browser, so routine compatibility batches only rebuild `hub` (not the site).
- **Discord hears of it.** After each CI run for a push to an emulator's or `frontend`'s `main`
  or for a version tag (`0.0.2`, `v1.0.0`), its `report.yml` puts the CI report on the release and
  tells the room for builds, also when the build failed. Bright green or red is
  a version, dark is a pre-release, and grey is a run that published nothing
  without failing. Stable releases use clean filenames without commit SHAs
  (`<id>-<platform>...`) so `/releases/latest/download/...` stays constant; see
  [release](playbooks/release.md). A database's `announce.yml` tells the room for compatibility
  about each new pull request, but not about a batch that a member or owner
  pushes to main. Both call forge, which has the script (`tools/announce.py`).
- **The webhooks are the organisation's Actions secrets,**
  `DISCORD_BUILDS_WEBHOOK` and `DISCORD_COMPATIBILITY_WEBHOOK`, for all public
  repositories, so a new emulator has them. Without them nothing is sent and
  nothing fails. Whoever can push to a repository can use them, so if messages
  come that nobody sent, an owner makes a new webhook and deletes the old one.
- **One origin.** All of it is under `emuforge.org`: keep nothing secret in the
  browser there, and publish no SVG or HTML that a stranger can change.
- **Known limits:** Pages is 1 GB a repository, and a release's file under
  2 GiB. The list of games is one page. With nesemu's 2,038 titles, it was 95 KB
  compressed (2026-12-01). Split it if one grows much larger.
