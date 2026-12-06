#!/usr/bin/env python3
"""Stops a shell command that is wrong for the person's role, and says what to do.

Reads a PreToolUse event on stdin. Exit 2 blocks, with the reason on stderr.
It is a steer and not security: GitHub's own rights are what enforces, and a
command this cannot read is let through.

Everyone: no force-pushes, no --all or --mirror pushes and no deletions in the
organisation, no game files in git, and no game file deleted, moved or
overwritten, anywhere.
Who may push to main or make repositories is in policy.json. Members otherwise
push branches. Contributors change nothing in the organisation but by pull
requests from a fork.
"""

import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

ROOT = Path(os.environ.get("CLAUDE_PROJECT_DIR") or Path(__file__).resolve().parents[2])
GAME = re.compile(
    r"\.(cci|xiso|iso|cso|chd|xbe|nes|fds|unf|unif|sfc|smc|gb|gbc|gba|n64|z64|v64|"
    r"md|gen|sms|gg|pce|cue|bin|rom|bios|col|sg|32x)$",
    re.I,
)
# Extensions that are also ordinary files are only game files outside of these uses.
ORDINARY = re.compile(r"(^|/)[A-Za-z0-9_.-]*\.md$")


def load(name):
    try:
        return json.loads((ROOT / name).read_text())
    except (OSError, ValueError):
        return {}


POLICY = load("policy.json")
ORG = POLICY.get("org", "emuforge")
ROLE = load(".harness/profile.json").get("role", "contributor")
MAY = {what for what in ("direct_push", "create_repos") if ROLE in POLICY.get(what, [])}


def block(why):
    print(why, file=sys.stderr)
    sys.exit(2)


def is_game(path):
    return bool(GAME.search(path)) and not ORDINARY.search(path)


def git(cwd, *args):
    try:
        out = subprocess.run(["git", "-C", cwd, *args], capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return out.stdout.strip() if out.returncode == 0 else ""


def tracked(cwd, path):
    """Whether git already has this file in one of the organisation's repositories, such as code of
    ours that is assembled to a .bin. A new one is still taken for game data."""
    return ours(git(cwd, "remote", "get-url", "origin")) and bool(git(cwd, "ls-files", "--error-unmatch", "--", path))


def ours(text):
    """Whether an address, or OWNER/NAME, is the organisation's."""
    return bool(re.search(rf"(^|github\.com[:/]|repos/|orgs/){re.escape(ORG)}(/|$)", text, re.I))


def commands(text):
    """The simple commands of a shell line."""
    lexer = shlex.shlex(text.replace("\n", " ; "), posix=True, punctuation_chars=";&|()")
    lexer.whitespace_split = True
    lexer.commenters = ""
    found = [[]]
    for token in lexer:
        if token and set(token) <= set(";&|()"):
            found.append([])
        else:
            found[-1].append(token)
    for words in found:
        while words and (re.match(r"^\w+=", words[0]) or words[0] in ("sudo", "env", "command", "time", "then", "do", "else", "{")):
            words = words[1:]
        if words:
            yield words


def push(cwd, args):
    options = [a for a in args if a.startswith("-")]
    plain = [a for a in args if not a.startswith("-")]
    remote = plain[0] if plain else git(cwd, "config", f"branch.{git(cwd, 'branch', '--show-current')}.remote") or "origin"
    where = git(cwd, "remote", "get-url", "--push", remote) or remote
    if not ours(where):
        return
    if any(o in ("--mirror", "--all", "--delete", "-d") for o in options) or any(p.startswith(":") for p in plain[1:]):
        block("Push the one branch you mean. Nothing is deleted, and not every branch is pushed.")
    if any(re.match(r"--force|-[a-zA-Z]*f", o) for o in options) or any(p.startswith("+") for p in plain[1:]):
        block("No force-pushes: results name commits, which have to stay. Ask the person first, who can do it themselves.")
    if ROLE not in ("owner", "member"):
        block(f"A contributor pushes to a fork: gh repo fork --remote, push the branch there, then open a pull request to {ORG}.")
    refs = [p.split(":")[-1].removeprefix("refs/heads/") for p in plain[1:]]
    refs = [git(cwd, "branch", "--show-current") if r == "HEAD" else r for r in refs]
    if "direct_push" not in MAY and "main" in (refs or [git(cwd, "branch", "--show-current")]):
        block("Your role does not push to main (policy.json). Push a branch and open a pull request.")


def github(args):
    """A gh command."""
    text = " ".join(args)
    at = [args[i + 1] for i, a in enumerate(args[:-1]) if a in ("-R", "--repo")]
    at += [a.split("=", 1)[1] for a in args if a.startswith("--repo=")]
    verb = tuple(args[:2])
    here = any(ours(a) for a in [*at, *args[2:3]]) or not at
    if verb in (("repo", "delete"), ("release", "delete"), ("release", "delete-asset"), ("repo", "archive"), ("issue", "delete"), ("label", "delete")):
        block("Nothing published is deleted from here: results and pictures name it. The person can do it themselves.")
    if verb == ("repo", "create") and any(ours(a) for a in args[2:]) and "create_repos" not in MAY:
        block(f"Your role does not make repositories in {ORG}. Propose the emulator instead (guides/playbooks/new-emulator.md).")
    if args[:1] == ["api"]:
        method = re.search(r"(?:-X\s*|--method[ =])(\w+)", text)
        writes = method.group(1).upper() != "GET" if method else bool(re.search(r"(^| )(-f|-F|--field|--raw-field|--input)", text))
        if writes and any(ours(a) for a in args):
            if method and method.group(1).upper() == "DELETE":
                block("Nothing is deleted in the organisation from here. The person can do it themselves.")
            if ROLE not in ("owner", "member"):
                block(f"A contributor changes nothing in {ORG} directly. Open an issue or a pull request.")
    if ROLE not in ("owner", "member") and here and verb in (
        ("pr", "merge"), ("label", "create"), ("label", "edit"), ("release", "create"), ("release", "upload"), ("release", "edit"), ("workflow", "run"), ("run", "rerun"), ("run", "cancel"),
    ):
        block(f"That is for members of {ORG}. Say what you need in your pull request or in an issue.")


def check(words, cwd):
    tool = Path(words[0]).name
    if tool in ("rm", "shred", "truncate", "unlink", "mv", "dd") and any(is_game(re.sub(r"^of=", "", w)) for w in words[1:]):
        block("Game files are the person's: never delete, move or change one. A title that must not be run is blocked in forge (data::BLOCKED).")
    if tool == "find" and "-delete" in words and any(is_game(w) for w in words):
        block("Game files are the person's: never delete one.")
    if tool == "git":
        args = words[1:]
        while args and args[0] in ("-C", "-c"):
            if args[0] == "-C" and len(args) > 1:
                cwd = os.path.join(cwd, os.path.expanduser(args[1]))
            args = args[2:]
        if args[:1] == ["push"]:
            push(cwd, args[1:])
        if args[:1] == ["add"] and any(is_game(a) and not tracked(cwd, a) for a in args[1:]):
            block("No game data in git. Free test ROMs are added only with their license beside them, by the person (guides/rules.md).")
    if tool == "gh":
        github(words[1:])
    return cwd


def main():
    try:
        event = json.load(sys.stdin)
        text = event["tool_input"]["command"]
        cwd = event.get("cwd") or str(ROOT)
        found = list(commands(text))
    except (ValueError, KeyError, TypeError):
        return
    for words in found:
        if words[0] == "cd" and len(words) > 1:
            cwd = os.path.join(cwd, os.path.expanduser(words[1]))
        else:
            check(words, cwd)


main()
