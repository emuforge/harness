# The emuforge harness

The way in to [emuforge](https://emuforge.org) for people and their AI agents.
emuforge is here to show, with working emulators, that people and their agents
can build and maintain good software, and that this way of working belongs in
open source. What we build makes that case: games that run, tests that anyone
can repeat, and licenses and credit done right.

Clone it, start your agent in it, and say what you want in plain words:

- "What is emuforge, and how can I help?"
- "What needs doing?"
- "Reproduce xbemu issue 12."
- "Test pull request 8 on my games."
- "Run my Xbox games and tell me what broke."
- "Fix what stops the most games."
- "Play back every movie I have the game for, and find the first one that
  loses sync."
- "Build a new front end on emuforge's cores."
- "Make our cores work in my front end."
- "Start a NES emulator."

It works out who you are to the project and what you can do, and knows how
each of these is done.

```
git clone https://github.com/emuforge/harness && cd harness
./harness doctor     # what you have, and what is missing
./harness sync       # every repository, into repos/
./harness clean      # inspect local build, sweep and perf caches (--yes to remove)
```

Start any agent that reads `AGENTS.md`. To ask questions, the clone is enough.
To work on something, you need git, the [GitHub CLI](https://cli.github.com/)
signed in, jq, and Rust to build anything. Everything works by hand too:
`./harness help`.

## Everyone can help

| | Contributor | Member | Owner |
|---|---|---|---|
| Report, reproduce and discuss issues | yes | yes | yes |
| Test and review pull requests | yes | yes | yes |
| Fix and build | from a fork | on a branch | on a branch, or on main while [`policy.json`](policy.json) says so |
| Playtest your own games, and send how far they got: run `/play` ([play](guides/playbooks/play.md)) | by a pull request | by a pull request | yes, straight to the database |
| Run your own games and send results | yes | yes | yes |
| Propose an emulator, and build it | yes | yes | yes |
| Label, assign, approve and merge | | yes | yes |
| Create an emulator's repositories | | | yes |

Your role is your membership of the GitHub organisation. There is nothing to
apply for before you can help. An agent is not needed either.

## What is here

| Path | What |
|---|---|
| [`AGENTS.md`](AGENTS.md) | where an agent starts |
| `harness` | the command |
| `policy.json` | which roles push to main and make repositories |
| `labels.json` | the labels every repository has |
| [`guides/commandments.md`](guides/commandments.md) | what every core has to have |
| [`guides/documentation.md`](guides/documentation.md) | how documentation and an emulator's page on the site are written |
| `guides/` | how it fits together, what an emulator has to be, how to port one, the rules, a guide for each role, a playbook for each kind of work |
| [`guides/logos.md`](guides/logos.md) | how every emulator's logo is made |
| `templates/` | a new emulator and its database, and the `emu` that every logo has |
| `.agents/skills/` | a skill for each playbook, in the [Agent Skills](https://agentskills.io/) format that agents share: `/play` starts a playtest |
| `.claude/` | for Claude Code: who you are at the start, and the guard. Its `skills` is `.agents/skills` |
| `repos/`, `.harness/` | your clones, and your role, the folders of your games and your results. Git ignores both |

```
python3 -m unittest discover -s tests && tests/new.sh     # the checks
```

GPL-3.0-or-later (`COPYING`).
