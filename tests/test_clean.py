"""Tests for ./harness clean: python3 -m unittest discover -s tests"""

import os
import shutil
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]


class HarnessClean(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        shutil.copy(HERE / "harness", self.root / "harness")
        shutil.copy(HERE / "policy.json", self.root / "policy.json")
        (self.root / ".harness").mkdir()
        (self.root / "repos").mkdir()
        (self.root / ".harness/libraries.json").write_text('{"test": ["/games"]}\n')
        (self.root / ".harness/profile.json").write_text('{"role": "owner"}\n')
        self.git_env = {
            **os.environ,
            "GIT_AUTHOR_NAME": "Test",
            "GIT_AUTHOR_EMAIL": "test@example.com",
            "GIT_COMMITTER_NAME": "Test",
            "GIT_COMMITTER_EMAIL": "test@example.com",
        }
        subprocess.run(["git", "init", "-q", "-b", "main", str(self.root)], check=True)
        (self.root / ".gitignore").write_text("/repos/\n/.harness/\n")
        subprocess.run(["git", "-C", str(self.root), "add", "harness", "policy.json", ".gitignore"], check=True)
        subprocess.run(["git", "-C", str(self.root), "commit", "-q", "-m", "init"], check=True, env=self.git_env)

    def tearDown(self):
        self.temp.cleanup()

    def make_repo(self, name):
        repo = self.root / "repos" / name
        repo.mkdir(parents=True)
        subprocess.run(["git", "init", "-q", "-b", "main", str(repo)], check=True)
        (repo / "README.md").write_text(f"# {name}\n")
        subprocess.run(["git", "-C", str(repo), "add", "README.md"], check=True)
        subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m", "init"], check=True, env=self.git_env)
        head = subprocess.run(
            ["git", "-C", str(repo), "rev-parse", "--short=12", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
        return repo, head

    def run_clean(self, *args):
        return subprocess.run(
            [str(self.root / "harness"), "clean", *args],
            cwd=self.root,
            capture_output=True,
            text=True,
        )

    def test_dry_run_preserves_everything_and_yes_removes_safe_caches(self):
        repo, head = self.make_repo("demoemu")
        compat = self.root / "repos/demoemu-compatibility/results"
        compat.mkdir(parents=True)

        # Cargo target, raw perf dumps, and a checkpoint state in local/ that must stay.
        (repo / "target/debug").mkdir(parents=True)
        (repo / "target/debug/bin").write_bytes(b"x" * 4096)
        (repo / "perf.data").write_bytes(b"perf")
        (repo / "local").mkdir()
        (repo / "local/run.perf.data").write_bytes(b"perf")
        (repo / "local/checkpoint.state").write_bytes(b"keep")
        (self.root / "perf.data.old").write_bytes(b"perf")

        # Sweeps: one published (older), one older unpublished, one active HEAD unpublished.
        published = "111111111111"
        older = "222222222222"
        (compat / f"2026-12-10-t000000-{published}-linux-x86_64.json").write_text("{}\n")
        for c in (published, older, head):
            d = self.root / f".harness/lab/demoemu/{c}"
            d.mkdir(parents=True)
            (d / "sweep.json").write_text("{}\n")

        # Packed batches: one published, one matching the active unpublished HEAD sweep.
        old_batch = self.root / f".harness/batches/demoemu-{published}"
        old_batch.mkdir(parents=True)
        (old_batch / f"2026-12-10-{published}-linux.json").write_text("{}\n")
        head_batch = self.root / f".harness/batches/demoemu-{head}"
        head_batch.mkdir(parents=True)
        (head_batch / f"2026-12-14-{head}-linux.json").write_text("{}\n")

        # Downloaded builds: oldest (referenced by unsent play), middle (unused), newest (kept by default).
        b_ref = self.root / ".harness/builds/demoemu/nightly-1"
        b_old = self.root / ".harness/builds/demoemu/nightly-2"
        b_new = self.root / ".harness/builds/demoemu/nightly-3"
        for idx, b in enumerate((b_ref, b_old, b_new), start=1):
            b.mkdir(parents=True)
            (b / "bin").write_bytes(b"b")
            ts = time.time() - (300 - idx * 60)
            os.utime(b, (ts, ts))
        unsent_play = self.root / ".harness/play/demoemu/nightly-1"
        unsent_play.mkdir(parents=True)
        (unsent_play / "lab").write_text("x\n")
        sent_play = self.root / ".harness/play/demoemu/sent/nightly-0"
        sent_play.mkdir(parents=True)
        (sent_play / "sweep.json").write_text("{}\n")

        # Dry run deletes nothing and reports kept active sweep/batch.
        dry = self.run_clean()
        self.assertEqual(dry.returncode, 0, dry.stderr)
        self.assertIn("Dry run only", dry.stdout)
        self.assertIn("active unpublished sweep", dry.stdout)
        self.assertIn("referenced by unsent play session", dry.stdout)
        self.assertTrue((repo / "target").exists())
        self.assertTrue((self.root / f".harness/lab/demoemu/{published}").exists())
        self.assertTrue(b_old.exists())

        # --yes removes targets, published/older sweeps, old batches, old unused builds, sent sessions, perf dumps.
        yes = self.run_clean("--yes")
        self.assertEqual(yes.returncode, 0, yes.stderr)
        self.assertIn("Cleaned ", yes.stdout)
        self.assertFalse((repo / "target").exists())
        self.assertFalse((repo / "perf.data").exists())
        self.assertFalse((repo / "local/run.perf.data").exists())
        self.assertFalse((self.root / "perf.data.old").exists())
        self.assertFalse((self.root / f".harness/lab/demoemu/{published}").exists())
        self.assertFalse((self.root / f".harness/lab/demoemu/{older}").exists())
        self.assertFalse(old_batch.exists())
        self.assertFalse(b_old.exists())
        self.assertFalse((self.root / ".harness/play/demoemu/sent").exists())

        # Preserved: active unpublished sweep & batch, newest build, unsent play build & session,
        # local checkpoints, harness config.
        self.assertTrue((self.root / f".harness/lab/demoemu/{head}").exists())
        self.assertTrue(head_batch.exists())
        self.assertTrue(b_new.exists())
        self.assertTrue(b_ref.exists())
        self.assertTrue(unsent_play.exists())
        self.assertTrue((repo / "local/checkpoint.state").exists())
        self.assertTrue((self.root / ".harness/libraries.json").exists())
        self.assertTrue((self.root / ".harness/profile.json").exists())

        # --all --yes removes the active unpublished sweep/batch and newest build,
        # while still keeping the build referenced by the unsent play session.
        all_yes = self.run_clean("--all", "--yes")
        self.assertEqual(all_yes.returncode, 0, all_yes.stderr)
        self.assertFalse((self.root / f".harness/lab/demoemu/{head}").exists())
        self.assertFalse(head_batch.exists())
        self.assertFalse(b_new.exists())
        self.assertTrue(b_ref.exists())
        self.assertTrue(unsent_play.exists())

    def test_clean_scoped_to_one_repo_leaves_others_alone(self):
        repo_a, _ = self.make_repo("alpha")
        repo_b, _ = self.make_repo("beta")
        (repo_a / "target").mkdir()
        (repo_b / "target").mkdir()

        res = self.run_clean("alpha", "--yes")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertFalse((repo_a / "target").exists())
        self.assertTrue((repo_b / "target").exists())

    def test_clean_reports_worktrees_and_untracked_root_files_without_deleting_them(self):
        repo, _ = self.make_repo("demoemu")
        wt = self.root / "repos/demoemu-wt"
        subprocess.run(["git", "-C", str(repo), "worktree", "add", "-q", "--detach", str(wt)], check=True)
        stray = self.root / "slot0.state"
        stray.write_bytes(b"state")

        res = self.run_clean("--yes")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("extra git worktree: repos/demoemu-wt", res.stdout)
        self.assertIn("untracked in harness: slot0.state", res.stdout)
        self.assertTrue(wt.exists())
        self.assertTrue(stray.exists())

    def test_clean_rejects_bad_repo_names(self):
        for bad in ("../etc", "a/b", "-x"):
            res = self.run_clean(bad)
            self.assertNotEqual(res.returncode, 0, bad)


if __name__ == "__main__":
    unittest.main()
