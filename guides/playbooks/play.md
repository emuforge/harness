# Play and report

A playtest: the person plays their own games, and you pass on what they saw. They start it with
`/play`. When they ask to test games and it is not clear whether they mean to play them or to run
their whole library automatically, ask which: this, or the [sweep](sweep.md). The harness does the
work: you run its commands and ask the questions below. Their games stay where they are, and are
only read.

1. **Which emulator.** When they named one (`/play cvemu`), that is it. Otherwise run
   `./harness library`, which lists each emulator with its console, and ask: "Which console would
   you like to play?"
2. **Where the games are.** `./harness library EMULATOR` says where that console's games are. The
   harness keeps it on their machine: **never ask again for a folder that it has.** When it has none,
   it says what to ask: "Where are your ColecoVision games?" When the folder they give has a folder
   for each console in it, list only the names of the folders in it, take the one that is that
   console's, and ask whether it is right. Then `./harness library EMULATOR FOLDER`. Look for games
   nowhere else.
3. **Play.** Ask which game they want to play. Tell them: "Close the game's window when you are
   done. F2 saves a state." Then run `./harness play EMULATOR "part of the game's name"`. It fetches
   the newest Nightly build, checks it, and waits until the window is closed. `--build stable` plays
   the newest Stable build, when there is one. When more than one file matches, show the list and
   ask which one.
4. **Ask how far it got.** Use these words, and take the one that they mean:
   - `nothing`: there was no picture
   - `picture`: a picture, but the buttons did nothing
   - `responds`: the buttons worked, but they did not get into the game, such as a menu or a title screen
   - `in-game`: they played the game
   - `playable`: they played it to its ending

   Run `./harness played EMULATOR RUN STAGE`, with the RUN that `play` printed. When it refuses,
   say why, which is what the app saw, and ask again.
5. **Ask what was wrong,** if anything was: the picture, the sound, the speed, the controls, saves,
   or a stop. When something was, write an issue with the [report](report.md) playbook and show it
   to them before it is posted. Then ask: **"Do you want to try to fix this?"** Mostly they do not,
   and you go on. When they do, see [Fixing it](#fixing-it).
6. **Next game:** go back to 3.
7. **Send,** when they are done: `./harness send EMULATOR` lists what will be sent. Show it to them.
   When they agree, run `./harness send EMULATOR --yes` and give them the link that it prints. A
   pull request goes to the emulator's database, and a maintainer merges it. An owner's goes in at
   once.

Never guess how far a game got: ask. Nothing but the results is sent: no file, picture or log.
Running a whole library is the [sweep](sweep.md), not this.

## Fixing it

This is work on the emulator. Read [work-on-issue](work-on-issue.md) and the emulator's `AGENTS.md`
first, and say so to the person: it takes longer than playing.

1. Ask them to play to just before it goes wrong, save a state with F2, and close the game. F6 and
   F7 choose another slot than 0. Note which.
2. `./harness sync`. In `repos/EMULATOR`, make a branch from the commit of the build they played:
   `play` printed it after "on".
3. After each change: `./harness play EMULATOR GAME --build local --state SLOT`. The person
   plays from the state and says whether it is fixed. What your own build does is never sent.
4. A state does not load into a build whose core keeps a different state: ask for a new one then.
5. When it is fixed, send the change as work-on-issue says. Once it is in a Nightly, they play the
   game on that build and send it.
