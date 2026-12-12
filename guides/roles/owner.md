# Owner

An administrator of the organisation. You can do all a [member](member.md) does.

- **Push to main** in emuforge's repositories once the checks pass, while
  `policy.json` has `owner` in `direct_push`. Only move main forward. GitHub can
  say that a rule was bypassed; that is expected then. Do not change the rules
  themselves unless asked to.
- **Create repositories** for an emulator: `./harness launch`
  ([new-emulator](../playbooks/new-emulator.md)).
- **Cut stable releases** for an emulator or `frontend`: `./harness release`
  ([release](../playbooks/release.md)).
- **Ask first** about anything that cannot be taken back with a new commit: a
  version's release or tag, a deletion, the domain, members and their rights,
  branch rules, and secrets. An emulator's builds for each commit, and the
  pictures of a batch that was looked at, need no more asking.
- Look at `./harness queue` before starting something new. When somebody else
  has a pull request open on it, help with theirs.
