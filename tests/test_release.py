"""Tests for ./harness release note extraction and preflight validation."""

import os
import shutil
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run_git(repo: Path, *args: str) -> str:
    res = subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True,
        capture_output=True,
        text=True,
    )
    return res.stdout.strip()


class ReleaseNotesTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="harness-release-test-"))
        self.addCleanup(lambda: shutil.rmtree(self.tmp, ignore_errors=True))
        for item in ("harness", "policy.json", "labels.json"):
            shutil.copy2(ROOT / item, self.tmp / item)

        # Fake gh binary so preflight runs offline without GitHub access.
        self.bin_dir = self.tmp / "bin"
        self.bin_dir.mkdir()
        fake_gh = self.bin_dir / "gh"
        fake_gh.write_text(
            "#!/usr/bin/env bash\n"
            "if [[ $1 == run && $2 == list ]]; then\n"
            "  if [[ $* == *in_progress* ]]; then echo 0; else echo success; fi\n"
            "  exit 0\n"
            "fi\n"
            "exit 0\n",
            encoding="utf-8",
        )
        fake_gh.chmod(fake_gh.stat().st_mode | stat.S_IXUSR)

        self.env = os.environ.copy()
        self.env["PATH"] = f"{self.bin_dir}:{self.env['PATH']}"

    def make_repo(self, name: str, files: dict[str, str]) -> Path:
        origin = self.tmp / "origins" / f"{name}.git"
        origin.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "init", "--bare", "-q", str(origin)], check=True)

        repo = self.tmp / "repos" / name
        repo.mkdir(parents=True, exist_ok=True)
        run_git(repo, "init", "-q", "-b", "main")
        run_git(repo, "config", "user.name", "Test")
        run_git(repo, "config", "user.email", "test@example.com")
        run_git(repo, "remote", "add", "origin", str(origin))

        default_files = {
            ".github/workflows/ci.yml": "on:\n  push:\n    branches: [main]\n    tags: ['[0-9].*', 'v[0-9].*']\n",
            ".github/workflows/report.yml": "on: workflow_run\n",
        }
        default_files.update(files)
        for rel, content in default_files.items():
            path = repo / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")

        run_git(repo, "add", "-A")
        run_git(repo, "commit", "-q", "-m", "Initial commit")
        run_git(repo, "push", "-q", "-u", "origin", "main")
        return repo

    def run_release(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [str(self.tmp / "harness"), "release", *args],
            cwd=self.tmp,
            env=self.env,
            capture_output=True,
            text=True,
        )

    def test_extracts_matching_version_and_rewrites_relative_links(self):
        self.make_repo(
            "testemu",
            {
                "docs/releases.md": (
                    "# Releases\n\n"
                    "## 0.1.0-rc.1\n\n"
                    "Pre-release candidate only.\n\n"
                    "## 0.1.0 - Alpha baseline\n\n"
                    "First alpha baseline.\n\n"
                    "- See [Using testemu](using.md#controls) and [Attribution](../ATTRIBUTION.md).\n"
                    "- Compatibility: [emuforge.org](https://emuforge.org/emulators/testemu/).\n\n"
                    "## 0.0.1\n\n"
                    "Bootstrap tag.\n"
                )
            },
        )
        res = self.run_release("testemu", "0.1.0")
        self.assertEqual(res.returncode, 0, res.stderr + res.stdout)
        self.assertIn("Notes from:  docs/releases.md", res.stdout)
        self.assertIn("# testemu 0.1.0", res.stdout)
        self.assertIn("First alpha baseline.", res.stdout)
        self.assertNotIn("Pre-release candidate only.", res.stdout)
        self.assertNotIn("Bootstrap tag.", res.stdout)
        self.assertIn(
            "https://github.com/emuforge/testemu/blob/0.1.0/docs/using.md#controls",
            res.stdout,
        )
        self.assertIn(
            "https://github.com/emuforge/testemu/blob/0.1.0/ATTRIBUTION.md",
            res.stdout,
        )
        self.assertIn("https://emuforge.org/emulators/testemu/", res.stdout)

    def test_refuses_when_version_section_missing(self):
        self.make_repo(
            "testemu",
            {"docs/releases.md": "# Releases\n\n## Unreleased\n\nNot cut yet.\n"},
        )
        res = self.run_release("testemu", "0.1.0")
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("no release notes for '0.1.0'", res.stderr)

    def test_allows_explicit_notes_override(self):
        self.make_repo("testemu", {})
        notes = self.tmp / "custom.md"
        notes.write_text("# testemu 0.1.0\n\nCustom notes.\n", encoding="utf-8")
        res = self.run_release("testemu", "0.1.0", "--notes", str(notes))
        self.assertEqual(res.returncode, 0, res.stderr + res.stdout)
        self.assertIn("Custom notes.", res.stdout)

    def test_falls_back_to_changelog_for_frontend(self):
        self.make_repo(
            "frontend",
            {"CHANGELOG.md": "# Changelog\n\n## v0.1.0\n\nInitial alpha frontend.\n"},
        )
        res = self.run_release("frontend", "0.1.0")
        self.assertEqual(res.returncode, 0, res.stderr + res.stdout)
        self.assertIn("Notes from:  CHANGELOG.md", res.stdout)
        self.assertIn("# emuforge 0.1.0", res.stdout)
        self.assertIn("Initial alpha frontend.", res.stdout)


if __name__ == "__main__":
    unittest.main()
