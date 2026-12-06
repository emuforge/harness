"""The guard, for each role: python3 -m unittest discover -s tests"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
GUARD = HERE / ".claude/hooks/guard.py"


class Guard(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        shutil.copy(HERE / "policy.json", self.root)
        (self.root / ".harness").mkdir()
        for name, owner in (("ours", "emuforge"), ("fork", "someone")):
            repo = str(self.root / name)
            subprocess.run(["git", "init", "-q", "-b", "main", repo], check=True)
            url = f"git@github.com:{owner}/xbemu.git"
            subprocess.run(["git", "-C", repo, "remote", "add", "origin", url], check=True)

    def tearDown(self):
        self.temp.cleanup()

    def blocked(self, role, command, where="ours"):
        (self.root / ".harness/profile.json").write_text(json.dumps({"role": role}))
        event = json.dumps({"tool_input": {"command": command}, "cwd": str(self.root / where)})
        env = {**os.environ, "CLAUDE_PROJECT_DIR": str(self.root)}
        done = subprocess.run([sys.executable, str(GUARD)], input=event, text=True, env=env, capture_output=True)
        self.assertIn(done.returncode, (0, 2), done.stderr)
        return done.returncode == 2

    def test_who_may_push_to_main(self):
        for command in ("git push", "git push origin main", "git push origin HEAD", "git push origin topic:main"):
            self.assertFalse(self.blocked("owner", command), command)
            self.assertTrue(self.blocked("member", command), command)
            self.assertTrue(self.blocked("contributor", command), command)
            self.assertTrue(self.blocked("anonymous", command), command)

    def test_members_push_branches_and_contributors_push_to_forks(self):
        self.assertFalse(self.blocked("member", "git push -u origin topic"))
        self.assertTrue(self.blocked("contributor", "git push -u origin topic"))
        self.assertFalse(self.blocked("contributor", "git push -u origin main", "fork"))
        self.assertTrue(self.blocked("contributor", "cd ../ours && git push origin topic", "fork"))
        self.assertTrue(self.blocked("contributor", "git -C ../ours push origin topic", "fork"))

    def test_nobody_forces_or_deletes(self):
        for command in (
            "git push --force origin topic", "git push -f", "git push origin +main", "git push --force-with-lease",
            "git push origin :topic", "git push --delete origin topic", "git push --mirror",
            "gh repo delete emuforge/xbemu", "gh release delete v1 -R emuforge/xbemu",
            "gh api -X DELETE repos/emuforge/xbemu",
        ):
            self.assertTrue(self.blocked("owner", command), command)

    def test_only_owners_make_repositories(self):
        command = "gh repo create emuforge/nes --public"
        self.assertFalse(self.blocked("owner", command))
        self.assertTrue(self.blocked("member", command))
        self.assertTrue(self.blocked("contributor", command))
        self.assertFalse(self.blocked("contributor", "gh repo create someone/nes --public"))

    def test_a_contributor_changes_nothing_in_the_organisation(self):
        for command in (
            "gh pr merge 3", "gh label create x -R emuforge/xbemu", "gh release create x -R emuforge/xbemu", "gh workflow run publish.yml -R emuforge/hub",
            "gh api -X PUT repos/emuforge/hub/pages", "gh api repos/emuforge/hub/issues -f title=x",
        ):
            self.assertTrue(self.blocked("contributor", command), command)
            self.assertFalse(self.blocked("member", command), command)
        for command in ("gh pr create -R emuforge/xbemu", "gh api repos/emuforge/xbemu", "gh issue create -R emuforge/xbemu", "gh issue comment 3 -R emuforge/xbemu", "gh pr review 3 --comment -R emuforge/xbemu", "gh pr checkout 3"):
            self.assertFalse(self.blocked("contributor", command), command)

    def test_game_files_are_left_alone_and_kept_out_of_git(self):
        for command in (
            "rm 'My Games/a b.cci'", "rm -f /games/*.nes", "mv a.sfc b.sfc", "echo x && rm a.iso", "git add -f a.smc",
            "find /games -name '*.nes' -delete", "truncate -s 0 game.xiso", "git add bios_dumps/coleco.col",
        ):
            self.assertTrue(self.blocked("owner", command), command)
        for command in ("rm notes.md", "git add README.md docs/status.md", "ls /games/*.nes", "git add src/nes.rs"):
            self.assertFalse(self.blocked("owner", command), command)

    def test_a_bin_that_git_has_in_our_repositories_can_be_added_again(self):
        for name in ("ours", "fork"):
            repo = str(self.root / name)
            (self.root / name / "boot.bin").write_bytes(b"code")
            subprocess.run(["git", "-C", repo, "add", "boot.bin"], check=True)
            env = {**os.environ, "GIT_AUTHOR_NAME": "a", "GIT_AUTHOR_EMAIL": "a@b", "GIT_COMMITTER_NAME": "a", "GIT_COMMITTER_EMAIL": "a@b"}
            subprocess.run(["git", "-C", repo, "commit", "-q", "-m", "x"], check=True, env=env)
            (self.root / name / "boot.bin").write_bytes(b"new code")
        self.assertFalse(self.blocked("owner", "git add boot.bin"))
        self.assertFalse(self.blocked("owner", f"git -C {self.root / 'ours'} add boot.bin", "fork"))
        self.assertTrue(self.blocked("owner", "git add game.bin"))
        self.assertTrue(self.blocked("owner", "git add boot.bin game.bin"))
        self.assertTrue(self.blocked("owner", "git add boot.bin", "fork"))

    def test_what_cannot_be_read_is_let_through(self):
        self.assertFalse(self.blocked("contributor", "echo 'unfinished"))


if __name__ == "__main__":
    unittest.main()
