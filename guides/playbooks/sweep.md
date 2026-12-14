# Run a library

Only the person's own games, in the folder they named. Of those, only the
[games that databases have](../rules.md#games): retail, unlicensed ones only where
an owner decided so, and none that are or could be pornographic.
Choose them before the sweep, and tell the person how many are left out.

1. `./harness library SYSTEM FOLDER [FOLDER...]`, once. It stays on their machine. A system with games in more
   than one folder, such as msemu's Master System and Game Gear, names them all, and each sweep runs them all. A lab made with `forge-sweep` never opens
   a file or folder whose name has `[BIOS]` or `(Enhancement Chip)`. **nesemu's lab does not have this rule yet.**
2. **Ask how much of the machine to use** before more than a few games, and say
   how long it takes: games x seconds / jobs. Stop when they say so. What is
   done is kept, and the next sweep goes on from there.
3. `./harness sweep EMULATOR --jobs 4`. The build's commit must be on GitHub, and
   without changes, for the results to be published.
4. `./harness summary EMULATOR` groups the failures by cause. Compare them with
   the site: a game that did better there is run again first
   ([fix-regression](fix-regression.md)).
5. Tell the person what was run, what stopped, the causes that stop the most
   games, and what is new since the last results.

A sweep says how far games get, and nothing about their speed. Each result has its
evidence ([what each one needs](https://github.com/emuforge/forge#rules)):

- **Responds:** the lab measured that the controls change the picture. On a deterministic
  console it can do that with nobody there, from one state with different buttons.
- **In game:** that, and an agent or a person saw that the picture was of the game and
  not of a menu.
- **Playable:** it was run to its end, by a movie whose ending was seen (with credit to its
  authors), or by a person who played it.

Then [publish](publish-results.md), or [work](work-on-issue.md) on the cause that
stops the most games. After a fix, run the games it stopped
(`--again OUTCOME`), and some that worked. Once older sweeps in `.harness/lab/EMULATOR/`
are superseded or published, remove them with `./harness clean EMULATOR --yes`.
