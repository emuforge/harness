#!/usr/bin/env bash
# Makes an emulator from the templates in a copy of the harness, and checks
# it and its database as their own CI would. Give FORGE, a checkout of forge.
set -euo pipefail
here=$(cd "$(dirname "$0")/.." && pwd)
forge=${FORGE:-$here/repos/forge}
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
cp -R "$here"/{harness,policy.json,labels.json,templates,COPYING} "$work/"
cd "$work"
./harness new testemu console "Test Console" >/dev/null
if grep -rnE '@(ID|SYSTEM|NAME|ORG)@' repos; then echo 'a placeholder is left' >&2; exit 1; fi
find repos -name '*.orig' | grep . && { echo 'a copy is left' >&2; exit 1; }
if ./harness new testemu console "Test Console" 2>/dev/null; then echo 'it was made twice' >&2; exit 1; fi
if ./harness new ../x console "Test Console" 2>/dev/null; then echo 'a path was taken as a name' >&2; exit 1; fi
# An MPL-2.0 one says so everywhere, and allows nothing under the GPL. Its database is as any other's.
if ./harness new mplemu console2 "Test Console 2" LGPL-3.0 2>/dev/null; then echo 'another license was taken' >&2; exit 1; fi
./harness new mplemu console2 "Test Console 2" MPL-2.0 >/dev/null
cmp repos/mplemu/COPYING templates/licenses/MPL-2.0
cmp repos/mplemu-compatibility/COPYING COPYING
grep -q '^license = "MPL-2.0"$' repos/mplemu/Cargo.toml
grep -q '^license = "GPL-3.0-or-later"$' repos/testemu/Cargo.toml
if grep -rn 'GPL' repos/mplemu --include='*.md' --include='*.toml'; then echo 'an MPL-2.0 emulator names the GPL' >&2; exit 1; fi
if find repos -name '*.orig' | grep .; then echo 'a copy is left' >&2; exit 1; fi
if grep -rnE '@(ID|SYSTEM|NAME|ORG|LICENSE)@' repos; then echo 'a placeholder is left' >&2; exit 1; fi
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
# launch checks: refuses a single-commit emulator dump even when attribution is filled in,
# and passes once the scaffold and implementation milestones are committed separately.
cd "$work"
ln -s "$forge" repos/forge
git -C repos/testemu-compatibility -c user.name=Test -c user.email=test@example.com commit -q -m 'Initial database'
sed -i.orig 's/TO DO/done/g' repos/testemu/ATTRIBUTION.md
mv repos/testemu/ATTRIBUTION.md.orig "$(mktemp)"
git -C repos/testemu add -A
git -C repos/testemu -c user.name=Test -c user.email=test@example.com commit -q -m 'Single commit dump'
if out=$(./harness launch testemu 2>&1); then echo 'launch accepted a 1-commit emulator' >&2; exit 1; fi
grep -q 'only 1 commit' <<<"$out" || { echo "unexpected launch error: $out" >&2; exit 1; }
printf '\n- Milestone recorded\n' >>repos/testemu/ROADMAP.md
git -C repos/testemu add ROADMAP.md
git -C repos/testemu -c user.name=Test -c user.email=test@example.com commit -q -m 'Record first milestone'
if out=$(./harness launch testemu 2>&1); then echo 'launch accepted an emulator without controller assets' >&2; exit 1; fi
grep -q 'controller.svg is missing' <<<"$out" || { echo "unexpected launch error: $out" >&2; exit 1; }
mkdir -p repos/testemu/assets/controller
printf '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 260"/>\n' >repos/testemu/assets/controller/testemu-controller.svg
printf 'version = 1\nemulator = "testemu"\nviewbox = [400, 260]\n' >repos/testemu/assets/controller/testemu-layout.toml
git -C repos/testemu add assets/controller
git -C repos/testemu -c user.name=Test -c user.email=test@example.com commit -q -m 'Add controller assets'
./harness launch testemu >/dev/null
echo 'new: all passed'
