import base64
import tempfile
import unittest
from pathlib import Path

from src.commands import Shell
from src.parser import parse_command
from src.vfs import VFS


class EmulatorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "vfs.csv"
        self.original = ("path,type,content\n/a,dir,\n/a/b,dir,\n"
                         "/a/b/c,dir,\n/a/b/c/t.txt,file,YWJjCmRlZgo=\n")
        self.path.write_text(self.original, encoding="utf-8")
        self.vfs = VFS(self.path)
        self.shell = Shell(self.vfs)

    def run_command(self, command):
        return self.shell.execute(command)[0]

    def test_parser(self):
        self.assertEqual(parse_command("  ls   /a  "), ("ls", ["/a"]))
        self.assertEqual(parse_command(" "), ("", []))

    def test_navigation_and_reverse(self):
        self.assertEqual(self.run_command("ls /"), "a")
        self.run_command("cd /a/b/c")
        self.assertEqual(self.vfs.cwd, "/a/b/c")
        self.assertEqual(self.run_command("rev t.txt"), "cba\nfed")
        self.run_command("cd ..")
        self.assertEqual(self.vfs.cwd, "/a/b")
        self.assertTrue(self.run_command("cd /missing").startswith("Ошибка:"))
        self.assertEqual(self.vfs.cwd, "/a/b")

    def test_mkdir_only_in_memory(self):
        self.run_command("mkdir /new")
        self.assertIn("new", self.run_command("ls /"))
        self.assertTrue(self.run_command("mkdir /new").startswith("Ошибка:"))
        self.assertTrue(self.run_command("mkdir /no/child").startswith("Ошибка:"))
        self.assertEqual(self.path.read_text(encoding="utf-8"), self.original)
        self.assertNotIn("/new", VFS(self.path).entries)

    def test_errors_and_controls(self):
        for command in ("bad", "exit x", "ls -l", "rev /a", "mkdir"):
            self.assertTrue(self.run_command(command).startswith("Ошибка:"))
        self.assertTrue(self.shell.execute("exit")[1])
        self.assertTrue(self.shell.execute("clear")[2])
        self.assertTrue(self.run_command("uname"))

    def test_invalid_csv(self):
        for data in ("bad,header\n", "path,type,content\n/a,file,???\n",
                     "path,type,content\n/a/b,dir,\n"):
            self.path.write_text(data, encoding="utf-8")
            with self.assertRaises(ValueError):
                VFS(self.path)


if __name__ == "__main__":
    unittest.main()
