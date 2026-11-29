#!/usr/bin/env bash
# Makes an emulator from the templates in a copy of the harness, and checks
# it and its database as their own CI would. Give FORGE, a checkout of forge.
set -euo pipefail
here=$(cd "$(dirname "$0")/.." && pwd)
forge=${FORGE:-$here/repos/forge}
work=$(mktemp -d)
cp -R "$here"/{harness,policy.json,labels.json,templates,COPYING} "$work/"
cd "$work"
./harness new testemu console "Test Console" >/dev/null
if grep -rnE '@(ID|SYSTEM|NAME|ORG)@' repos; then echo 'a placeholder is left' >&2; exit 1; fi
find repos -name '*.orig' | grep . && { echo 'a copy is left' >&2; exit 1; }
if ./harness new testemu console "Test Console" 2>/dev/null; then echo 'it was made twice' >&2; exit 1; fi
if ./harness new ../x console "Test Console" 2>/dev/null; then echo 'a path was taken as a name' >&2; exit 1; fi
cd repos/testemu
cargo generate-lockfile
cargo fmt --all --check
cargo clippy --workspace --all-targets --locked -- -D warnings
cargo test --workspace --locked
! command -v cargo-deny >/dev/null || cargo deny check
cargo run --locked --manifest-path "$forge/Cargo.toml" -p forge-docs -- check .
[[ ! -e book.toml ]] || { echo 'the site makes the documentation, and not mdBook' >&2; exit 1; }
cargo run --locked --manifest-path "$forge/Cargo.toml" --bin forge -- check ../testemu-compatibility
git -C ../testemu-compatibility add -A
for file in emulator.json titles.json README.md COPYING results/.gitkeep .github/workflows/check.yml; do
  git -C ../testemu-compatibility ls-files --error-unmatch "$file" >/dev/null
done
echo 'new: all passed'
