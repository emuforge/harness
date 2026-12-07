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
- **A timer finds what is new, and no token is needed.** The site reads every emulator's `docs/`
  and newest builds each time it is made, and no repository tells it anything. GitHub leaves out
  most runs of a timer: with both set for once an hour, the site's timer ran 5 times and the hub's 4 times
  from 2026-11-29 to 2026-11-30, with 6 to 14 hours between runs. So both are set for every 15 minutes.
- **What games do is on the site as soon as the hub has it.** The site's pages of games read the
  hub's API in the browser, so only the hub has to be made again after a batch. A member runs
  `publish.yml` in `hub` to have it at once.
- **Discord hears of it.** After each CI run for a push to an emulator's main or
  for a version's tag, its `report.yml` puts the CI report on the release and
  tells the room for builds, also when the build failed. Bright green or red is
  a version, dark is a pre-release, and grey is a run that published nothing
  without failing. A database's `announce.yml` tells the room for compatibility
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
