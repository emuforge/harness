# Test and measure with movies

For an emulator of a deterministic console. Read [movies](../movies.md) first.
For the Xbox and others that are not, use [sweep](sweep.md).

**Until an emulator's lab has `movies`,** building that is the work: the first
emulator that needs it puts the shared part (reading formats, finding the
person's ROM for a movie, hashes, pieces, results) into forge
([change-shared](change-shared.md)).

1. Choose movies that can be used ([movies](../movies.md#which-movies-can-be-used))
   and keep them outside the person's library. Match them to the person's own
   ROMs by hash, on their machine. Nothing about their library is sent.
2. Say how many matched, how long the movies are and how long it should take.
   Ask how much of the machine to use.
3. Give each movie its level of trust, with the reason and the source. Start
   with the short ones at level 1 or 2, from power-on.
4. Run them. For each one, report frame N of M, and the last build's N.
5. **If a level 1 or 2 movie lost sync,** first check what it assumes (ROM,
   region, RAM, controllers, resets). Then find the first frame, and the first
   instruction, that differ from the base. Write a small test for what is
   wrong. If the base is wrong, show it with a test program or documentation.
   Fix it for all games ([work-on-issue](work-on-issue.md)).
6. **For speed,** choose a fixed set of movies that are in sync. Measure
   instructions and time before and after, on this machine and a slow one.
   Profile the slowest. All of them must still be in sync to the end. Say
   when a change helps one and costs another.
7. Publish results with each movie's authors, license and link. Never the movies,
   games, savestates or traces, as a trace shows the game's code.
