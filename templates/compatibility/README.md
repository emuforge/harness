# @ID@'s compatibility database

What @NAME@ titles do on [@ID@](https://github.com/@ORG@/@ID@), shown on
[@ORG@.org](https://@ORG@.org/emulators/@ID@/). How it fits with the
other repositories is in
[forge](https://github.com/@ORG@/forge#how-it-fits-together), which has
the formats.

| File | What |
|---|---|
| `emulator.json` | the emulator |
| `titles.json` | what titles are called, sorted by id, one a line |
| `results/<batch>.json` | what one build did on one host. It says when it was made, which puts batches in order. What it found is never edited: a newer one replaces what is shown |

Pictures are not in git. Each batch names a tar in a
[release](https://github.com/@ORG@/@ID@-compatibility/releases) here, and
the newest pictures of each title are on this repository's Pages.

## Changing it

Everything goes through a pull request, from a person or an agent, and a
maintainer merges it. The check on the pull request reads the files and runs
nothing.

- **Results:** the [harness](https://github.com/@ORG@/harness)
  says how to run titles and publish what `@ID@-lab pack` wrote. Look at
  the pictures first. They are published when the pull request is merged.
- **Names:** correct a title's name in `titles.json`. What else it is called
  goes in `aliases`, which the search uses. `"pictures": false` is for
  real retail games for adults.
- **Which games:** retail games only for now, and no pornographic ones
  ([rules](https://github.com/@ORG@/harness/blob/main/guides/rules.md#games)).
- **A title that breaks:** open an issue in
  [@ID@](https://github.com/@ORG@/@ID@/issues).

What a run can say, and what was seen:

| | |
|---|---|
| **Responds** | from the same moment, a run without buttons and runs with different ones gave different pictures, or a person who played it says that the buttons worked. It can be a menu |
| **In game** | the same, with the directions, and somebody saw in the picture that it was the game, or a person played the game. A demo that Start ends does not count |
| **Playable** | it was run to its end: by a movie whose ending somebody saw, with credit to who made it, or by a person who played it |

A game that has not been run to its end can still be playable. Never send game data, movies,
savestates or logs.
