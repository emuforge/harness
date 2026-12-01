# Make a core faster

For a stepped core that is right already. The goal is less work for **the same output, to
the last bit**. A change that makes a frame differ is a fault, and not a trade.
nesemu did this first. [What it did, and what did not help](https://github.com/emuforge/nesemu/blob/main/docs/performance.md),
is there as an example.

**It is a short loop: count, try, compare, time, keep it or drop it.** A round takes minutes. Say
how long something takes before you start it. **A check before a commit or a push takes a minute or
two,** and nobody waits for more. A run over every game and movie is never a condition
for those, and neither is a check that is many times slower, such as nesemu's `shadow`. Both are for
owners and maintainers, with the full sweep that brings the compatibility information up to date.

## What it needs

- **A developer program** of the emulator, with the commands that forge's
  [`tools/builds.py`](https://github.com/emuforge/forge/blob/main/tools/builds.py)
  names: it hashes each frame's memory, picture, sound and state, loads states in
  the middle, and times frames. nesemu's is `apps/nesemu-dev`.
- **Games in play:** movies ([which can be used](../movies.md#which-movies-can-be-used)), and buttons that look
  random but are the same each time. A title screen mostly waits, so its times say
  little. Look at pictures: a movie that lost sync can stay in a menu.
- **A mix of the console's hardware,** such as cartridge boards. What helps one can do
  nothing for another. Keep a small list for each round, and all games for the end.
- **A profiler that works.** Try it before anything else (on Linux,
  `perf stat -e cycles:u,instructions:u true`). When it is missing or the system does not allow it,
  [ask the person](../rules.md#working-together), and do not make one of your own in its place.
- **The older build,** kept as a program. It is what each change is compared with.

## The loop

1. **Find where the time goes,** in several games. Then **count how often an idea could
   apply** before you build it: instructions in loops that wait, lines that did
   not change, samples without a change. Counts do not depend on what else runs.
2. **Try it in the smallest way** that gives a number. Independent ideas can be tried
   side by side, each in its own worktree, with its own branch and few threads. Agents
   that try them need the same rules, tools and time limit. **They never use `git stash`:** all worktrees of a repository
   share one list of stashes, so one can take or drop another's work. They commit on their own branch. Afterwards, each idea has to be
   checked again on top of the others.
3. **Write down why the output cannot change.** The usual reason is: *nothing can be seen
   before this time*. That time may be too early. **It may never be too late.**
   Everything that could bring it forward has to end it: writes, loaded states,
   resets and the frame's end.
4. **Compare** with the older build: `builds.py compare --headless`, and `builds.py reload`
   when something is kept from one frame to the next. Do not go on while a frame
   differs, also when its picture is the same. Find its cause from the first frame that
   differs. Commit what is the same.
5. **Time it** with `builds.py times`. Where the computer is busy or changes its clock speed, the same build can take twice as long from
   one run to the next. `perf stat -e instructions:u,cycles:u` helps then: instructions hardly change. On a busy computer, only large differences mean
   something. For numbers that are published, use `--quiet`, and time a copy of the
   build against itself first. **Find out why it is faster.** If the reason is not
   what you thought, there can be a simpler way. nesemu tried a table of decoded instructions,
   found that the gain came from something else, and left the table out.
6. **Give the person a build to run early,** as one plain command. Whole-app CPU use
   can be mostly something else, such as the window or the sound
   ([how to measure it](../frontends.md#lean-from-the-core-to-the-screen)).
   Look at what the app does with each frame too, and **time it in the app itself, not only in a small program.** snesemu's app
   worked out each dot's colour with nested iterators. In eight games, one plain loop took 14 to 26 µs a frame in place of 66 to 81. The same
   idea was 20% faster for nesemu's colour table in a small program, and no faster in its app (15 µs both ways).
7. **Keep notes of each round:** what was tried, on what, and the result. Ideas that
   failed count too, as the next emulator would try them again.

## What comparing games does not show

Games use little of what a console can do. In nesemu, a fault was put in on
purpose, and all 340 runs and 25 movies of the quick check still agreed.
**So each time that is found ahead needs a test of its own:** make
random states of the hardware, find the time, then step exactly and check that nothing
happens before it. Also needed:

- **A check beside the fast code,** that runs the exact code too and compares
  everything that is saved. It makes tests slow, so keep it as a switch for developers
  ([how](../commandments.md#the-standard-build)), with one quick test that always
  compares both.
- **Test programs** of the console, and all of the core's own tests. A change for speed can
  break the setup of an older test. **Never weaken a test.** Change its setup so that it
  checks the same thing, and say why.
- **Other regions and kinds of the console, and runs without a picture.**

## Before it goes to main

1. Run the test programs and a small, mixed set of games and movies on the commit that is to go to
   main, with all that the change affects. A game that only the new build runs has nothing
   to be compared with. Compare it with the [base](compare-with-base.md).
2. A port that was compared with its base in full does not have to be again for a
   change like this, when nothing differs from the older build. **The base is for new
   hardware, and for finding what is wrong.**
3. Run `tools/check.sh`, and keep it quick. A [sweep](sweep.md) of the library is for its
   results, and not a check before a push.
4. **Document each change that stays:** what it does, why the output is the same,
   which hardware has it, and what was checked. Compare times only with the emulator's
   own older build, on the same computer, and say which. There is
   [no comparison with other projects](../rules.md#code-and-credit), and no claim that was not measured.
   When the whole work is a large gain, say so in `docs/overview.md` too, with what was checked
   ([how](../documentation.md#the-overview)).
5. Put the tools that you made in a repository, with their documentation: in forge what any
   emulator can use, and in the emulator's what is for its console
   ([how](change-shared.md)).
