# What has gone wrong before

## Running games
- **Without a surface nothing is drawn.** A core without a window can run a game
  and have no picture. Check that you can *see* before you trust a run.
- **A still picture is not a game that is ready.** Fades keep still, and a title
  screen can be up before it takes input. Wait for a screen you know, and for
  it to stay.
- **Something that looks like the game can be a cutscene.** Only a measurement
  that input changes the picture tells them apart, made when the player can
  act. A knocked-down player or a parked car rightly shows nothing.
- **A menu answers input too.** It takes somebody who looked to say it was the
  game.
- **The number of different pictures proves nothing.** A video has many.
- **The first boot is special.** Without a saved game, many games force a long
  introduction, and a profile alone may not end that. Reach a save once.
- **Do not judge speed while other games run.** How far games get stays the
  same, but a game without a frame limit went from 296 to 72 frames a second.
- **The same build and game can differ between runs.** Run a failure again before
  calling it a regression. Hosts do not play alike, so test that a game gets
  somewhere and lasts, not that each frame is the same.

- **A movie that loses sync may be right to.** One made on an inaccurate
  emulator fails on an accurate one. Know what it was made on before you change
  anything (guides/movies.md).

## Finding causes
- **What a game imports is not what stops it.** The kernel functions that xbemu
  lacks are imported by most games and stopped none of them. Games relaunching
  stopped the most, and only running them showed it.
- **Work on causes and not on games.** One cause can stop dozens.
- **An automatic test does not lower what somebody saw.** It never says more than
  "shows a picture", which is no regression by itself.

## One binary
- **A libretro front end never launches a core.** It loads a library into its own
  process, so no flag can reach it.
- **glibc refuses to load an ordinary executable** ("cannot dynamically load
  position-independent executable"), even if it exports the right names. A
  library with an entry point can be both run and loaded
  (guides/frontends.md).

## Data
- **Do not pack during a sweep.** A game that is still running has a record that
  says "crashed", for the case that it never writes its own.
- **A name on a disc can be cut, odd or missing** (`LOTR3`), and so can a file's.
- **Compressed and trimmed images do not match whole-disc hashes.**
- **Logs name files on the person's machine.** Never publish them.
- **Results name a commit.** Squashing or rebasing it away makes them impossible
  to reproduce.

## GitHub
- **Browsers cannot fetch a release's files** (no CORS headers). Pages can serve
  them.
- **A repository has one Pages site,** and a deploy replaces all of it.
- **A workflow's own token cannot start one in another repository.** The hub and
  the site go by the clock.
- **You cannot approve your own pull request,** and an agent that uses your
  account is you.
- **Point a domain at Pages only when it is verified or claimed.** Until then
  somebody else can take it.
