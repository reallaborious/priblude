import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from PyQt5.QtWidgets import QApplication

import priblude

__version__ = "0.0.1"


class MenuTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name) / "My snippets"
        self.root.mkdir()

    def test_menu_selection(self):
        folder = self.root / "Čaj & kafa"
        folder.mkdir()
        (folder / "First").write_bytes(b"first")
        (folder / "Second").write_bytes(b"second")
        (self.root / "A").write_bytes(b"file")
        tray = priblude.SystemTrayIcon(self.root)
        self.assertFalse(tray.icon().isNull())
        submenu, file = tray.right_menu.actions()
        self.assertEqual((submenu.text(), file.text()), ("Čaj && kafa", "A"))
        with patch.object(priblude, "read_file") as read:
            submenu.menu().actions()[0].trigger()
            read.assert_called_once_with(folder / "First")

    def test_windows_text(self):
        path = self.root / "пример.txt"
        cases = [
            ("", ""),
            ("no newline", "no newline"),
            ("one\n", "one"),
            ("\ufeffČaj\r\nчај\r\n", "Čaj\nчај"),
            ("two\r\n\r\n", "two\n"),
        ]
        with patch.object(sys, "platform", "win32"), patch.object(priblude, "QApplication") as qt:
            for content, expected in cases:
                with self.subTest(content=content):
                    path.write_bytes(content.encode("utf-8"))
                    priblude.read_file(path)
                    qt.clipboard.return_value.setText.assert_called_once_with(expected)
                    qt.reset_mock()

    @unittest.skipUnless(sys.platform.startswith("linux"), "X11 only")
    def test_x11_primary_selection(self):
        path = self.root / "snippet"
        path.write_bytes(b"example\n")
        with patch.object(priblude.xerox, "copy") as copy:
            priblude.read_file(path)
            copy.assert_called_once_with("example", xsel=True)

    @unittest.skipUnless(sys.platform == "win32" and os.environ.get("GITHUB_ACTIONS"),
                         "Uses the Windows runner's system clipboard")
    def test_windows_shortcut_and_clipboard_after_exit(self):
        script = shutil.copy(priblude.__file__, self.root)
        menu = self.root / "menu"
        menu.mkdir()
        (menu / "пример").write_bytes("Čaj ☕\r\n".encode("utf-8"))
        # Start outside the script directory, as a desktop shortcut can.
        # Select the first item while the real popup event loop is running.
        driver = """
import runpy
import sys
from PyQt5.QtCore import QTimer
from PyQt5.QtWidgets import QApplication

app = QApplication([])
def select():
    menu = app.activePopupWidget()
    menu.actions()[0].trigger()
    menu.close()

QTimer.singleShot(100, select)
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name='__main__')
"""
        subprocess.run([sys.executable, "-c", driver, script, "-q"],
                       cwd=self.root.parent, check=True, timeout=20)
        self.assertEqual(self.app.clipboard().text(), "Čaj ☕")
