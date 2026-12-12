---
name: release
description: Cut a stable release (or tagged pre-release) for an emuforge emulator or frontend: preflight checks, release notes, annotated version tag, CI publishing, Discord announcement, and hub/site refresh. Use for "cut a release", "tag 0.0.2", "publish a stable release", or checking release readiness.
---

Run `./harness whoami` if the role is not known yet, and read the guide it
names. Then read `guides/playbooks/release.md` and follow it. `guides/rules.md`
holds throughout. Always run `./harness release TARGET VERSION` without `--yes`
first and show the owner the preflight output before tagging.
