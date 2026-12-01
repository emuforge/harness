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
                     hub, hourly: one API of every database
                      │
           emuforge.github.io, hourly: the site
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
- **Live when somebody starts it.** Hub is set for :07 and site for :27 each hour,
  and GitHub can skip that for hours: on 2026-11-30, the hub did not run on
  its own between 01:53 and 07:56. So after a batch, a member runs `publish.yml` in
  `hub`, then in `emuforge.github.io`.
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
- **The site is made again after each build of an emulator.** When a CI run for a push passed, its
  `report.yml` also starts the site's `publish.yml`, so that Nightly goes to the new
  pre-release. A run's own token cannot do that, so this needs another Actions secret of the
  organisation, `SITE_TOKEN`. **It is a fine-grained token for `emuforge.github.io` only, with
  "Actions: read and write" and nothing else.** An owner makes it, and a new one before it expires.
  Without it nothing fails, and the button changes after the site's next hourly run. With one that has expired,
  that step of `report.yml` fails, but not the build. Whoever can push to a repository
  can use it to run, stop or delete that site's workflow runs, but not to change its code.
- **One origin.** All of it is under `emuforge.org`: keep nothing secret in the
  browser there, and publish no SVG or HTML that a stranger can change.
- **Known limits:** Pages is 1 GB a repository, and a release's file under
  2 GiB. The list of games is one page, which is too little for a console with
  thousands of them.
