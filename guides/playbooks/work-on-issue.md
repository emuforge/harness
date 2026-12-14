# Work on an issue

1. Take one that is `ready`, or ask in the issue when it is not clear. Check that
   nobody has it: assignees, linked pull requests and recent comments. Say that
   you are starting, and say so too if you stop.
2. `./harness sync`. Read the repository's `AGENTS.md`, `docs/status.md` and the
   part you will change.
3. **See the problem before you fix it.** Write the test that fails.
4. A feature outside the [base](../commandments.md#the-base) does not go in a
   core. Build it as an [extra](../commandments.md#extras), an optional crate of its
   own that plugs in, in `extras/` or elsewhere. Do not add a build option that
   can change the core's results or speed.
   **A script or a tracer that helped you will help the next person.** Add it in the same piece of work: to forge's `tools/` when it knows
   no console, and to the emulator's when it does. It has no paths of your own, it has tests that run with the repository's checks, and
   it is in its documentation ([how](change-shared.md)). Two that are there: forge's
   [`tools/pictures.py`](https://github.com/emuforge/forge/blob/main/tools/pictures.py) takes pictures of many games, also without buttons, and
   compares two builds. mdemu's [`tools/bios.py`](https://github.com/emuforge/mdemu/blob/main/tools/bios.py) finds out what games
   read and wait for, and tries values ([its steps](https://github.com/emuforge/mdemu/blob/main/docs/development.md)).
5. Fix the cause for all games. If it takes a special case for one game, you have
   not found it yet.
6. Run the repository's checks (`tools/check.sh` in an emulator; the README
   elsewhere). For the emulator's behavior, also run the games in the issue and
   some that worked ([sweep](sweep.md)), or the movies that cover what you
   changed ([movie-tests](movie-tests.md)). For speed, measure before and after,
   with nothing else running.
7. **Is it something big?** Then change the emulator's page on the site, `docs/overview.md`, in the same
   piece of work ([what is big, and how](../documentation.md#the-overview)). In any case,
   nothing on it may be untrue after your change. A change to how parts run or talk to each
   other, or new hardware, also changes [its page](../documentation.md#how-the-system-is-explained).
8. Send it the way your role does (`./harness whoami`). The text says what was
   wrong, what changed and why, what was run and on what, **what was not run**,
   and how agents were used. `Fixes #12` closes the issue.
9. Stay with it: answer reviews, and fix what the checks find.
10. **Clean up when done:** once the change is pushed or the pull request is opened (and no
    other agent is building in that checkout), run `./harness clean REPO --yes` (or
    `cargo clean`) and remove any temporary worktrees, baseline binaries or scratch files
    ([rules](../rules.md#cleaning-up-local-artifacts)).

Keep it to one thing. What you find on the way becomes an issue.
