# Report something that is wrong

1. Look for it first: `gh search issues --owner emuforge "words"`, closed ones
   too. If it is there, add what is new (another machine or build) and stop.
2. Try the newest build. Say so if it is gone there.
3. Write it with the form for its kind (`game` or `bug`) in the emulator's
   repository: what you did step by step, what you expected, what happened, the
   build's commit, the game's title ID and release, the machine, and the
   settings that are not the default.
4. If it worked on an earlier build, name that one. It is the most useful thing
   a report can have.
5. Take the paths and names out of a log, and quote the lines that matter.
   Never attach a game, a save, a BIOS or a savestate.
6. Show the person the text, then post it when they agree. A form is filled in
   on GitHub: give them its link and the text for each field, or use
   `gh issue create` with the same headings.

A vulnerability is never an open issue (guides/rules.md).
