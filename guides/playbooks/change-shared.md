# Change what emulators share

`forge`, `hub`, the site, `.github` and this harness are used by every emulator.

1. Say which repositories change and in which order, before the first edit.
   A change starts in forge and ends at the site.
2. **A format:** published batches stay readable. A changed field needs a new
   `SCHEMA` and the old one is still read. Everything refuses fields it does not
   know, so **what reads a new field goes out before what writes it**. Labs use
   forge at one commit and refuse a newer database until they move to a newer
   forge. That includes builds people already have.
3. Give forge its tests and push it. Then set the new commit in the hub, the site
   and each emulator's lab (`rev` in `Cargo.toml`), and run their checks.
4. **Workflows** in forge are used from `main`, so a mistake there stops every
   database at once. Test with one by hand. Keep the job that handles other
   people's files without rights, and pin actions to a commit.
5. **Moving code out of an emulator** (a lab's sessions, records and packing):
   first write down what it needs from the console as a trait. Then move it
   with its tests, and have the first emulator use it and pass its checks
   before the second one does.
6. Nothing shared names one emulator. When something has to differ, the emulator
   says so in its own files.
7. Run the workflows in order, look at the site, and update this harness if the
   way of working changed.
