# Change what emulators share

`forge`, `hub`, the site, `.github` and this harness are used by every emulator.

**When something belongs here:** it knows no console, and the next emulator will
need it. This is true of code, and also of a way to test, a checklist, or
something that went wrong. **The first emulator that needs it makes it shared, in
the same piece of work,** and uses the shared one. It does not wait for the
second. Code and tools go in forge, and what people and agents do goes in this
harness: a playbook with its skill, the commandments, the spec, the template, or
[what has gone wrong before](../gotchas.md). What is about one console stays with
its emulator. What compares other projects stays private.

While shared code is not pushed yet, an emulator can use it by its path on that
machine. **Before the emulator itself is pushed,** it names a commit of forge that
is on GitHub (`rev`), as its CI has nothing else.

1. Say which repositories change and in which order, before the first edit.
   A change starts in forge and ends at the site.
2. **A format:** published batches stay readable. A changed field needs a new
   `SCHEMA` and the old one is still read. Everything refuses fields it does not
   know, so **what reads a new field goes out before what writes it**. Labs use
   forge at one commit and refuse a newer database until they move to a newer
   forge. That includes builds people already have.
   **When published data lacks what the new version needs,** forge gets a command that adds it,
   such as `forge upgrade`. Its tests show that nothing that was found changes. What it adds is
   something that anyone can check, such as when a release was published. Try it on
   copies of all databases, look at every field that changes, and run the new hub on the copies before
   anything is pushed. **Never guess what is missing:** refuse it.
3. Give forge its tests and push it. Then set the new commit in the hub, the site
   and each emulator's lab (`rev` in `Cargo.toml`), and run their checks.
4. **Workflows** in forge are used from `main`, so a mistake there stops every
   database at once. Test with one by hand. Keep the job that handles other
   people's files without rights, and pin actions to a commit. **What fetches
   something is tried again, and nothing else is. Before you push a change to an emulator's own
   `.github/workflows`, let its running builds end,** or they cannot publish
   ([both](../gotchas.md#github)).
5. **Moving code out of an emulator** (a lab's sessions, records and packing):
   forge is MPL-2.0, so **code that was ported from a project under the GPL or LGPL cannot move there**
   ([find out where each part is from](../rules.md#code-and-credit)). For the rest,
   first write down what it needs from the console as a trait. Then move it
   with its tests, and have the first emulator use it and pass its checks
   before the second one does.
6. Nothing shared names one emulator. When something has to differ, the emulator
   says so in its own files.
7. Run the workflows in order, look at the site, and update this harness if the
   way of working changed.
