#!/usr/bin/env bash
# Tells the agent whom it works for. What this prints is added to the session.
cd "${CLAUDE_PROJECT_DIR:-$(dirname "$0")/../..}" || exit 0
./harness whoami 2>&1 || echo 'Your role is not known (./harness doctor). Act as for a contributor: forks and pull requests.'
[[ -d repos/forge ]] || echo 'Nothing is cloned yet: ./harness sync'
exit 0
