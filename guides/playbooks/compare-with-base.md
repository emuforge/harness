# Compare a port with its base

This is also for an emulator [written from scratch](../from-scratch.md#how-it-is-tested), with
another emulator as a **reference** that is only run. Its source is not read, so it never explains a
difference, and it is never the proof.

For a stepped core. It finds what is wrong with a port much sooner than playing
does, and says when a port is done. `forge-bench` in
[forge](https://github.com/emuforge/forge) does it, and knows no console.

**What it finds about the base's project is private** ([rules](../rules.md)). Keep
the config, the cores and the results outside every repository. In an emulator's
documentation, say what agrees with the base and what does not. Publish no
comparison of speed or quality.

1. **Build both as libretro cores,** the base at its commit and the port from a
   small adapter, until forge's own is there. Give the base the options that make
   it do the same work: the same region, no filters, no overscan, no hacks for
   speed, the same RAM at power-on, and **nothing that its front end draws**,
   such as a crosshair.
2. **Write the config:** `forge-bench` without a command shows its form. Use one
   script of buttons for all games. It gets past title screens, and then moves
   and presses.
3. **Run the test programs first,** and then every game of the person's that the
   port should run. They name the folder, and say how much of the machine to
   use.

   ```
   forge-bench lockstep --config C --games FOLDER --work W --out results.json
   ```

4. **Read the result before you believe it.** It has to have the number of games
   you expect. Look at the errors, and at the games whose memory hardly changes:
   they may not have run. Keep the results of the last build, and look for games
   that were the same then and differ now.
5. **Sort the games that differ,** by what their headers say, above all the board
   and the **input device**. Those that need something the port does not have
   yet are not faults.
6. **Work on causes, from the first difference:** `forge-bench first` shows the
   first bytes that differ. Then find the write that made each byte, and the
   reads before it, with a trace in a copy of the core.

   | What differs | Look at |
   |---|---|
   | bytes that a game copies or adds up from memory it never wrote | what that memory has at power-on |
   | return addresses on the stack | when an interrupt is taken |
   | a counter that runs while the game waits, in a few frames only | timing, or where the frame ends. Find out which: it is not known to be harmless |
   | more and more from one frame on | a real fault: find its first instruction |
   | only pictures | drawing, or what the base's front end draws |

   **The base can be the one that is wrong.** Before you change the port to agree,
   [find out which one is right](../porting.md#4-make-the-original-the-test).

7. **Fix the cause for all games,** with a test that fails without the fix. Run
   everything again, and not only the games that it was for.
8. **Sound:** `forge-bench sound` compares recordings. Compare all channels
   together first. When they differ, mute all but one in both, in a copy of the
   core. Muting can itself change how a recording begins, so check again with
   all of them.
9. **Speed:** `forge-bench speed` runs base, port, port, base on one CPU, with
   games that are always the same ones. A difference smaller than its noise
   means nothing. Keep the line about the machine with the times. Compare
   only when **both do the same work**: a port without sound is not finished.
   The person sets the CPU's governor and boost, and nobody else does.
   **Two builds of one port can differ by 4% only because their code is at
   other addresses.** Time an identical copy of the old build as well, to see the
   noise. When a game that the change did not touch is slower too, compare the
   functions that it runs (`objdump -d`, without addresses), and build both with
   `RUSTFLAGS="-C llvm-args=-align-all-functions=6"`. This is to find the cause:
   the standard build is the same as before.
   For a port that is out, use its
   [speed standard](../commandments.md#the-standard-build).
10. **Look and listen too.** Agreement with the base does not say that the app
    shows the right thing. [Test the app](test-app.md).

Say how many games were run, the frames for each, the commits of both, and what
was not compared. **A part of the games is only a part:** say so, and do not say
what all of them do until all of them have been run.
