import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SOURCE = Path(__file__).resolve().parents[1] / "Motivational_Quotes.py"


class NonInstallingCommands(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.home = self.root / "Synthetic Home"
        self.home.mkdir()
        self.project = self.root / "Project copy"
        self.project.mkdir()
        self.script = self.project / SOURCE.name
        shutil.copyfile(SOURCE, self.script)
        self.bundled = self.project / "Quotes.txt"
        self.bundled.write_text("Bundled example.\n", encoding="utf-8")
        (self.project / ".gitignore").write_text("fixture\n", encoding="utf-8")
        self.configs = [self.home / name for name in (".bashrc", ".zshrc", "_shell_setup.cmd")]
        for cfg in self.configs:
            cfg.write_bytes(b"# unchanged\n")
        self.env = {"HOME": str(self.home), "USERPROFILE": str(self.home)}
        self.before = {p.name: p.read_bytes() for p in self.project.iterdir()}

    def load_module(self):
        spec = importlib.util.spec_from_file_location("quote_fixture", self.script)
        module = importlib.util.module_from_spec(spec)
        with patch.dict(os.environ, self.env), patch.object(sys, "dont_write_bytecode", True):
            spec.loader.exec_module(module)
        return module

    def assert_project_and_config_unchanged(self):
        self.assertEqual({p.name: p.read_bytes() for p in self.project.iterdir()}, self.before)
        for cfg in self.configs:
            self.assertEqual(cfg.read_bytes(), b"# unchanged\n")

    def test_import_does_not_create_user_data_or_modify_shell_config(self):
        self.load_module()
        self.assertEqual(set(self.home.iterdir()), set(self.configs))
        self.assert_project_and_config_unchanged()

    def test_cli_help_does_not_install_or_create_user_data(self):
        result = subprocess.run([sys.executable, str(self.script), "--help"], cwd=self.project,
                                env={**os.environ, **self.env, "PYTHONIOENCODING": "utf-8"},
                                text=True, encoding="utf-8", capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Show one quote", result.stdout)
        self.assertEqual(set(self.home.iterdir()), set(self.configs))
        self.assert_project_and_config_unchanged()

    def test_offline_display_reads_bundle_without_moving_project_files(self):
        app = self.load_module()
        with patch.object(app, "fetch_quote_from_web", return_value=None), patch.object(app, "type_effect") as output:
            self.assertEqual(app.main([]), 0)
        self.assertIn("Bundled example.", output.call_args.args[0])
        self.assertTrue(Path(app.CACHE_FILE).is_file())
        self.assertFalse(Path(app.QUOTES_FILE).exists())
        self.assert_project_and_config_unchanged()

    def test_add_uses_existing_user_location_and_keeps_bundle_unchanged(self):
        app = self.load_module()
        self.assertEqual(app.main(["add_quote", "A new example."]), 0)
        self.assertEqual(Path(app.QUOTES_FILE).read_text(encoding="utf-8"), "Bundled example.\nA new example.\n")
        self.assert_project_and_config_unchanged()


if __name__ == "__main__":
    unittest.main()
