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

- **The site also reads each emulator's repository** when it is built: its logo
  and its `docs/` ([documentation](documentation.md)).
- **Nothing lists the emulators.** The hub, the site and this harness find a
  public `<emulator>-compatibility` repository with an `emulator.json`.
- **Git holds text.** Releases keep every picture, and Pages has the newest. A
  browser cannot fetch a release's files.
- **Everything after the databases can be made again.** When something looks
  wrong, look at the database first, then run the workflow again.
- **Live in under two hours.** Hub at :07 and site at :27 each hour, when GitHub
  is on time. A member can run `publish.yml` in `hub`, then in
  `emuforge.github.io`.
- **One origin.** All of it is under `emuforge.org`: keep nothing secret in the
  browser there, and publish no SVG or HTML that a stranger can change.
- **Known limits:** Pages is 1 GB a repository, and a release's file under
  2 GiB. The list of games is one page, which is too little for a console with
  thousands of them.
