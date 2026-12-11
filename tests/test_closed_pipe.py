import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import Motivational_Quotes as app


class ClosedPipeTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.home = self.root / "Home fixture"
        self.home.mkdir()
        self.script = self.root / "Motivational_Quotes.py"
        shutil.copyfile(app.__file__, self.script)
        (self.root / "Quotes.txt").write_text("Pipe fixture.\n", encoding="utf-8")
        self.env = {**os.environ, "HOME": str(self.home), "USERPROFILE": str(self.home), "PYTHONIOENCODING": "utf-8"}

    def test_closed_stdout_pipe_exits_without_a_traceback(self):
        for args in (["--offline"], ["--offline", "--plain"]):
            with self.subTest(args=args):
                read_fd, write_fd = os.pipe()
                os.close(read_fd)
                try:
                    result = subprocess.run([sys.executable, str(self.script), *args], cwd=self.root,
                                            env=self.env, stdout=write_fd, stderr=subprocess.PIPE, timeout=10)
                finally:
                    os.close(write_fd)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertEqual(result.stderr, b"")

    def test_open_stdout_pipe_still_gets_the_quote(self):
        result = subprocess.run([sys.executable, str(self.script), "--offline", "--plain"], cwd=self.root,
                                env=self.env, capture_output=True, text=True, encoding="utf-8", timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "Pipe fixture.\n")
