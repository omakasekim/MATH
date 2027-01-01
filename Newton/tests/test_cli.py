import contextlib
import io
import os
import stat
import sys
import tempfile
import unittest
from unittest import mock

from newton import cli


def run(*argv):
    """Run the command line and return its exit code, output, and error output."""
    out, err = io.StringIO(), io.StringIO()
    with mock.patch.object(sys, "argv", ["newton", *argv]), \
            contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            cli.main()
            code = 0
        except SystemExit as stop:
            code = stop.code
    return code, out.getvalue(), err.getvalue()


class TestCommandLine(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = folder.name

    def path(self, name):
        return os.path.join(self.folder, name)

    def fake_chrome(self, script):
        path = self.path("chrome")
        with open(path, "w", encoding="utf-8") as f:
            f.write("#!/bin/sh\n" + script)
        os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR)
        return mock.patch.object(cli, "_find_chrome", return_value=path)

    def test_export_reports_the_size_of_the_file(self):
        path = self.path("book.html")
        code, out, _ = run("export", "-o", path)
        self.assertEqual(code, 0)
        self.assertIn(f"({os.path.getsize(path):,} bytes)", out)

    def test_pdf_export_uses_chrome(self):
        path = self.path("book.pdf")
        with self.fake_chrome('for a in "$@"; do case "$a" in --print-to-pdf=*) echo PDF > "${a#*=}";; esac; done\n'):
            code, out, _ = run("export", "-o", path)
        self.assertEqual(code, 0)
        self.assertTrue(os.path.exists(path))
        self.assertIn("to PDF", out)

    def test_pdf_export_falls_back_to_html(self):
        for chrome in (self.fake_chrome("exit 1\n"), mock.patch.object(cli, "_find_chrome", return_value=None)):
            with chrome:
                code, out, _ = run("export", "-o", self.path("book.pdf"))
            self.assertEqual(code, 0)
            self.assertIn("exporting HTML instead", out)
            self.assertTrue(os.path.exists(self.path("book.html")))
            os.remove(self.path("book.html"))

    def test_errors_are_one_line(self):
        for argv in (("export", "-o", self.path("missing/book.html")), ("serve", "--port", "99999"),
                     ("orbit", "-e", "1.5")):
            code, _, err = run(*argv)
            self.assertEqual(code, 1, argv)
            self.assertTrue(err.startswith("newton: error: "), err)
            self.assertEqual(err.count("\n"), 1, err)

    def test_orbit_reports_the_largest_error(self):
        # After one revolution the energy is back where it was; on the way it was not
        _, out, _ = run("orbit", "-e", "0.5", "--dt", "0.002", "--steps", "3142")
        line = next(text for text in out.splitlines() if "Energy Variation" in text)
        self.assertGreater(float(line.split(":")[1]), 1e-5)


if __name__ == "__main__":
    unittest.main()
