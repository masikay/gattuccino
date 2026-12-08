"""Ending a Nautilus left running with no window and old stylesheets."""

import os
import subprocess
import tempfile
import unittest

from gattuccino import nautilus


class FakeDesktop:
    """The session bus as gdbus answers it, and a config folder with the stylesheets."""

    def __init__(self, folder):
        self.config_dir = f"{folder}/config"
        os.makedirs(f"{self.config_dir}/gtk-4.0")
        self.owned, self.windows, self.pid = True, "{}", 4242
        self.calls = []

    def run(self, *command):
        method = command[command.index("--method") + 1]
        self.calls.append(method)
        out = {
            "org.freedesktop.DBus.NameHasOwner": "(true,)" if self.owned else "(false,)",
            "org.freedesktop.DBus.Properties.Get": f"(<@a{{sas}} {self.windows}>,)",
            "org.freedesktop.DBus.GetConnectionUnixProcessID": f"(uint32 {self.pid},)",
            "org.gtk.Actions.Activate": "()",
        }[method]
        return subprocess.CompletedProcess(command, 0, out + "\n", "")

    def killed(self):
        return "org.gtk.Actions.Activate" in self.calls


class RefreshTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        folder = self._tmp.name
        self.desktop = FakeDesktop(folder)
        self.proc = f"{folder}/proc"
        os.makedirs(f"{self.proc}/4242")
        ticks = os.sysconf("SC_CLK_TCK")
        self.boot = 1_000_000
        with open(f"{self.proc}/stat", "w") as f:
            f.write(f"cpu 1 2 3\nbtime {self.boot}\n")
        # started 100 seconds after boot
        fields = ["S"] + ["0"] * 18 + [str(100 * ticks)] + ["0"] * 10
        with open(f"{self.proc}/4242/stat", "w") as f:
            f.write("4242 (nautilus) " + " ".join(fields) + "\n")
        self.io(0, 0)
        self.stylesheet(self.boot + 200)      # changed after it started

    def tearDown(self):
        self._tmp.cleanup()

    def io(self, read, write):
        with open(f"{self.proc}/4242/io", "w") as f:
            f.write(f"rchar: 9\nwchar: 9\nread_bytes: {read}\nwrite_bytes: {write}\ncancelled_write_bytes: 0\n")

    def stylesheet(self, when, name="gattuccino-accent.css"):
        path = f"{self.desktop.config_dir}/gtk-4.0/{name}"
        open(path, "w").close()
        os.utime(path, (when, when))

    def refresh(self, during_pause=lambda: None):
        return nautilus.refresh(self.desktop, proc=self.proc, sleep=lambda _: during_pause())

    def test_ends_an_idle_nautilus_with_old_stylesheets(self):
        self.assertTrue(self.refresh())
        self.assertTrue(self.desktop.killed())

    def test_leaves_one_with_a_window(self):
        self.desktop.windows = "{'/org/gnome/Nautilus/window/1': ['file:///home/u']}"
        self.assertFalse(self.refresh())
        self.assertFalse(self.desktop.killed())

    def test_leaves_one_started_after_the_stylesheets_changed(self):
        self.stylesheet(self.boot + 50)
        self.assertFalse(self.refresh())
        self.assertFalse(self.desktop.killed())

    def test_leaves_one_copying_files(self):
        self.assertFalse(self.refresh(during_pause=lambda: self.io(0, 4096)))
        self.assertFalse(self.desktop.killed())

    def test_does_not_start_one_that_is_not_running(self):
        self.desktop.owned = False
        self.assertFalse(self.refresh())
        self.assertEqual(self.desktop.calls, ["org.freedesktop.DBus.NameHasOwner"])

    def test_nothing_without_the_stylesheets(self):
        os.remove(f"{self.desktop.config_dir}/gtk-4.0/gattuccino-accent.css")
        self.assertFalse(self.refresh())
        self.assertEqual(self.desktop.calls, [])

    def test_leaves_one_whose_process_cannot_be_read(self):
        os.remove(f"{self.proc}/4242/io")
        self.assertFalse(self.refresh())
        self.assertFalse(self.desktop.killed())


if __name__ == "__main__":
    unittest.main()
