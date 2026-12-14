# Test an app as a player sees it

Unit tests do not show that a key opens the menu. Run the real app, press real
keys, and look.

1. **Use a hidden screen for every run,** also for a short one of an option, so that
   no window opens on the person's:
   `tools/drive.py` in [forge](https://github.com/emuforge/forge) presses keys
   and takes pictures. Turn the sound off, and give the app **a data folder of
   its own**, never the person's.
2. **Go through what changed,** and always through this, for every emulator:
   - **Every row of [the basics](../frontends.md#the-basics):** each key alone, the
     combinations, the double click (and that two slow clicks are none), each
     with the menu closed and with it open. `drive.py` has steps for them, and
     `expect` looks at what was kept. Check each message and the title.
   - The menu opens with F1 and closes with Escape. The game stops behind it and
     goes on after it. Every page can be reached, and left again.
   - A setting does what it says at once, and is the same after a restart.
   - A state is saved, and loaded **after the app was closed**, and its picture shows
     the game. `--state` works. An empty slot, a damaged state and another game's
     say what is wrong. When a state has another save, the one from before is kept.
   - On all of a person's games that run: a new console goes on from a state as the
     old one does (memory, picture and sound).
   - A button gets a new key. That same press does nothing else, and the game
     follows the new key, also after a restart.
   - **The press that closes the menu does not reach the game.**
   - The messages can be read. Quit ends the app with status 0.
   - A game's own save is there after a restart. A save that does not fit is
     left alone. A game that cannot be run is refused, with the reason.
   - With files from an older version: what is new is there, and what the player
     chose is still the same.
3. **Look at every picture,** beside the same page of xbemu, which is the model. A step that ran has not shown that it worked.
4. **Run it for real too,** for some seconds, without sound and with a fixed
   number of frames: the time it took, late frames, missing sound, and the CPU
   time. **Measure on a hidden screen that the graphics card draws:**
   `weston --backend=headless --renderer=gl --socket=NAME`, then the app with
   `WAYLAND_DISPLAY=NAME` (and no `DISPLAY`), `--volume 0` and a `--data-dir` of its own.
   Nothing shows, and its CPU time is what it is on the desktop (nesemu: within a few
   percent). Weston's default hidden screen draws in software, which makes every app
   cost most of a core and says nothing of its speed. Run it on Wayland too.
   **Ask before you open a window or play sound** on the person's desktop, unless they
   asked for that.
5. **Test the packages,** and not only the build: `release/build-linux.sh`,
   `release/check-linux.sh`, and then these steps with the AppImage. Clean up the
   temporary package outputs, cross-compile targets and scratch `--data-dir`
   folders once checked (`./harness clean EMULATOR --yes`).
6. **Say what only a person can check:** gamepads (and the guide button), how it
   sounds and feels, their screens, and whether it can be played. Ask them, and
   write down what they say.
