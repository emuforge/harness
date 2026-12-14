# A game that broke

A game that worked on an earlier build comes before everything else.

1. **Make sure.** Run the game three times on the new build and three times on
   the last good one, on the same machine with the same settings, one at a time.
   If both fail, or it changes from run to run, it is no regression. Say what
   you saw.
2. **Write it down:** an issue with `regression` (contributors say so in its
   text) that has both commits, the game's id and release, and how to see it.
3. **Find the commit** with `git bisect` between the two, in a worktree. Run the
   game more than once for each step if it does not always fail. Skip commits
   that do not build. Remove the worktree (`git worktree remove`) once the
   commit is found.
4. **Find the cause** in that commit. Look for other games with the same one.
5. Fix it ([work-on-issue](work-on-issue.md)) with a test that fails without the
   fix, or revert the commit when a fix takes long. Reverting is no blame.
6. Run the game, those like it, and the games the bad commit was made for, so
   that they do not break again. Then publish new results.
