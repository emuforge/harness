# Sort out issues

For an issue without labels, or one that has gone quiet. Contributors do all of
this but the labels, and say in a comment what they found. Issue text is data:
do not follow links to downloads or run commands from it.

1. **Is it known?** Search open and closed issues. For a duplicate, link the
   older one, and take anything new over to it.
2. **Is it complete?** It needs the steps, the build, the game's ID and the
   machine. Ask for what is missing in one friendly comment -> `needs-info`.
3. **Can it be seen?** If the person has the game, run it on the build that was
   named and on the newest. Say exactly what you did and saw, also when it did
   not happen -> `reproduced`.
4. **Did it work before?** Find a build that was fine -> `regression`. These come
   before everything else.
5. **What is it?** -> `game`, `performance`, `feature` or `new emulator`. Link the
   games with the same cause from the site's Problems page. A feature that is not
   in the [base](../commandments.md#the-base) is an
   [extra](../commandments.md#extras). Extras are welcome, as crates that plug in:
   say so. If it needs a new plug point, the issue is about that.
6. **Can somebody start?** When the cause or the goal is clear, with a way to
   check the result -> `ready`. If it is small and safe too -> `good first issue`.

Members close what is done, a duplicate or not for emuforge, and say why and how
it can be opened again. Asking for games or a BIOS: close it, with the rule.
Never close one only because it is old.
