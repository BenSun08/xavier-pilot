"""Exercise a source bundle and four skill-only previews in a disposable checkout."""
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from zipfile import ZipFile

from distribution import PRESETS, RELEASE
import prepare_release as draft


class Preview(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.source = Path(temp.name).resolve() / "repo"
        self.source.mkdir()
        self.output = self.source.parent / "output"
        self.git("init", "-q")
        for name in ("LICENSE", "README.md", "README.zh-CN.md", "CHANGELOG.md",
                     f"docs/releases/{RELEASE}.md", "software-engineering/references/working-rules.md"):
            path = self.source / name
            path.parent.mkdir(exist_ok=True, parents=True)
            path.write_bytes((draft.ROOT / name).read_bytes())
        for role in PRESETS["Complete"]:
            path = Path("software-engineering/skills") / role
            shutil.copytree(draft.ROOT / path, self.source / path)
        self.commit()

    def git(self, *args):
        return subprocess.check_output(["git", "-c", "core.hooksPath=/dev/null", "-c", "user.name=Pilot",
                                        "-c", "user.email=pilot@example.invalid", "-c", "commit.gpgsign=false",
                                        *args], cwd=self.source)

    def commit(self):
        self.git("add", ".")
        self.git("commit", "-qm", "Synthetic fixture")

    def test_pack_and_reopen(self):
        (self.source / "PROJECT.md").write_bytes(b"private placeholder")
        draft.prepare(self.source, self.output)
        manifest = json.loads((self.output / "manifest.json").read_bytes())
        self.assertEqual(manifest["revision"], self.git("rev-parse", "HEAD").decode().strip())
        self.assertEqual(manifest["version"], RELEASE)
        sums = (self.output / "SHA256SUMS").read_text().splitlines()
        self.assertEqual(len(sums), 6)
        for line in sums:
            digest, name = line.split("  ")
            self.assertEqual(sha256((self.output / name).read_bytes()).hexdigest(), digest)
        self.assertEqual(set(manifest["archives"]), {"offline", *PRESETS})
        for key, archive in manifest["archives"].items():
            with ZipFile(self.output / archive) as bundle:
                prefix = Path(archive).stem + "/"
                if key == "offline":
                    expect = self.git("ls-files").decode().splitlines()
                else:
                    expect = ["LICENSE"] + [f"skills/{role}/{leaf}" for role in PRESETS[key]
                                            for leaf in ("SKILL.md", "references/working-rules.md")]
                self.assertCountEqual(bundle.namelist(), [prefix + name for name in expect])
                for name in expect:
                    original = "software-engineering/" + name if name.startswith("skills/") else name
                    self.assertEqual(bundle.read(prefix + name), (self.source / original).read_bytes())
        with self.assertRaises(FileExistsError):
            draft.prepare(self.source, self.output)
        self.assertEqual((self.output / "SHA256SUMS").read_text().splitlines(), sums)

    def test_missing_blobs_stay_offline(self):
        # A local-only promisor lets a regression fetch files without contacting a service.
        clone = self.source.parent / "sparse"
        self.git("config", "uploadpack.allowFilter", "true")
        self.git("clone", "--quiet", "--sparse", "--filter=blob:none", "--no-local",
                 str(self.source), str(clone))
        self.source = clone
        before = self.git("rev-list", "--objects", "--missing=print", "HEAD")
        self.assertIn(b"?", before)
        with self.assertRaisesRegex(ValueError, "snapshot"):
            draft.prepare(clone, self.output)
        self.assertFalse(self.output.exists())
        self.assertEqual(self.git("rev-list", "--objects", "--missing=print", "HEAD"), before)

    def test_refuse_unreviewed_inputs(self):
        (self.source / "README.md").write_bytes(b"uncommitted change")
        with self.assertRaisesRegex(ValueError, "tracked changes"):
            draft.prepare(self.source, self.output)
        self.assertFalse(self.output.exists())
        (self.source / "PROJECT.md").write_bytes(b"private placeholder")
        self.commit()
        with self.assertRaisesRegex(ValueError, "private"):
            draft.prepare(self.source, self.output)
        self.assertFalse(self.output.exists())

    def test_refuse_extra_or_inconsistent_role_material(self):
        with self.assertRaisesRegex(ValueError, "outside"):
            draft.prepare(self.source, self.source / "out")
        rules = self.source / "software-engineering/references/working-rules.md"
        rules.write_bytes(b"drift")
        self.commit()
        with self.assertRaisesRegex(ValueError, "shared rules"):
            draft.prepare(self.source, self.output)
        rules.write_bytes((draft.ROOT / "software-engineering/references/working-rules.md").read_bytes())
        (self.source / "software-engineering/skills/xavier-pilot/note.md").write_bytes(b"unexpected")
        self.commit()
        with self.assertRaisesRegex(ValueError, "inventory"):
            draft.prepare(self.source, self.output)
        self.assertFalse(self.output.exists())

    def test_refuse_modified_role_or_link(self):
        entry = self.source / "software-engineering/skills/xavier-pilot/SKILL.md"
        entry.write_bytes(b"changed")
        self.commit()
        with self.assertRaisesRegex(ValueError, "role"):
            draft.prepare(self.source, self.output)
        (self.source / "alias").symlink_to("LICENSE")
        self.commit()
        with self.assertRaisesRegex(ValueError, "regular"):
            draft.prepare(self.source, self.output)
        self.assertFalse(self.output.exists())


if __name__ == "__main__":
    unittest.main()
