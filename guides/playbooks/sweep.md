# Run a library

Only the person's own games, in the folder they named. Of those, only the
[games that databases have](../rules.md#games): retail, unlicensed ones only where
an owner decided so, and none that are or could be pornographic.
Choose them before the sweep, and tell the person how many are left out.

1. `./harness library SYSTEM FOLDER`, once. It stays on their machine.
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

A sweep says how far games get. It says nothing about their speed, or whether
they can be played.

Then [publish](publish-results.md), or [work](work-on-issue.md) on the cause that
stops the most games. After a fix, run the games it stopped
(`--again OUTCOME`), and some that worked.
