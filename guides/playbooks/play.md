# Play and report

A playtest: the person plays their own games, and you pass on what they saw. It is for what an
automatic run cannot do: get past a menu, a name to enter or a long intro, so that the games that
are not in game yet move up. It goes quickly: you open one game after another, and they only play.
They start it with `/play`. When they ask to test games and it is not clear whether they mean to
play them or to run their whole library automatically, ask which: this, or the [sweep](sweep.md).
The harness does the work: you run its commands and ask the questions below. Their games stay where
they are, and are only read.

1. **Where the games are.** Run `./harness library`. It lists each emulator with its console and
   the folders that the harness has for it, which it keeps on their machine: **never ask again for
   a folder that it has.** When it has none, ask first: "Where are your games?" In the folder that
   they give, look only at the names of the folders (`find FOLDER -maxdepth 2 -type d`), take the
   one of each console that an emulator plays, and set each: `./harness library EMULATOR FOLDER...`.
   Look for games nowhere else.
2. **Which emulator.** When they named one (`/play cvemu`), that is it. Otherwise say which
   emulators you found games for, and ask: "I found games for these emuforge emulators: … Which
   would you like to playtest?"
3. **What they have.** `./harness games EMULATOR` finds which of their games the emulator runs,
   once for each build, and counts them as emuforge.org shows them: playable, in game, started (a
   picture or a menu), no picture, and not run yet. Show them those counts. It writes the games that
   are not in game yet to a list, lowest first, with each one's file: that is what to play. Then ask
   what they would like to focus on, such as:
   - the games that only show a picture or stop at a menu (the default),
   - games they know, or of a series, a kind or a language,
   - one game to play to its end (**playable**, the last step; see 6).
4. **Tell them how it goes,** once: "I will open the games one after another. When you got into
   the game, close its window: that counts as in game. When something is wrong while it is open,
   tell me what, and I will close it and open the next. F2 saves a state." Their closing a window
   is then their answer, as they were told.
5. **Quick fire.** Take the next game from the list, as they chose: one release of each title, the
   one in their language when there are several. Run `./harness play EMULATOR FILE` in the
   background, with the file from the list. It fetches the newest Nightly build, checks it, and ends
   when the window is closed. It prints the RUN after "played".
   - **The window was closed, and they said nothing:** `./harness played EMULATOR RUN in-game`, and
     open the next one at once.
   - **They tell you something while it is open:** `./harness stop EMULATOR` closes it. Take the
     stage that their words mean: `nothing` for no picture, `picture` when the buttons did nothing,
     `responds` when they could not get past a menu, a title screen or another wall, and `in-game`
     when they played but something was wrong, such as the sound. Ask one short question only when
     it is not clear. `./harness played EMULATOR RUN STAGE`, note what was wrong, and open the next.
   - **When `played` refuses,** say why in a line, which is what the app saw, such as no button
     held, and ask what happened. A game they only skipped is left out.

   Go on until they say that they are done. Never guess how far a game got: what they did with the
   window, or what they said, is the answer.
6. **Playable** is for those who want to sit and play a game through. They play it to its ending,
   in as many sittings as they like: F2 saves a state, and `--state SLOT` starts from one. When they
   reached its ending, `./harness played EMULATOR RUN playable`.
7. **What was wrong.** When they are done, go through what they told you. For each problem that is
   not known yet, write an issue with the [report](report.md) playbook, and show it to them before it
   is posted. Then ask: **"Do you want to try to fix any of these?"** Mostly they do not. When they
   do, see [Fixing it](#fixing-it).
8. **Send:** `./harness send EMULATOR` lists what will be sent. Show it to them. When they agree,
   run `./harness send EMULATOR --yes` and give them the link that it prints. A pull request goes
   to the emulator's database, and a maintainer merges it. An owner's goes in at once.

Nothing but the results is sent: no file, picture or log. Running a whole library is the
[sweep](sweep.md), not this.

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

## What an emulator needs for it

A Nightly build with its lab beside the app (`<id>-<label>-x86_64-linux-lab.tar.gz`), from a forge
whose lab has `play`, `list` and `play --control`. When `./harness games` or `play` says that a build
cannot do it yet, the emulator needs a newer forge: that is work on the emulator, and not for a
playtest.
