"""Nautilus, which goes on running when its last window is closed.

GTK reads the stylesheets of the user (`~/.config/gtk-4.0/gtk.css`, and the files it
imports: the flavor and the accent) once, when an application starts. So a Nautilus that
was started before the style or the accent changed keeps the old ones, and so does every
window it opens after, until it ends by itself, which can take a long time.

`refresh` ends it, with its own `kill` action, which is what `nautilus -q` does, when that
is safe: it has no window, it started before the stylesheets last changed, and it is not
copying or moving files (it has read or written nothing on disk for a moment). It is
started again, with the stylesheets as they are, when it is needed. A Nautilus with a
window open is left alone: the window keeps its colors until it is closed, and the
extension runs the sync again when the last one is.
"""

import os
import re
import time

NAME = "org.gnome.Nautilus"
STYLESHEETS = ("gtk.css", "gattuccino-accent.css")
QUIET = 0.5   # seconds with nothing read or written on disk


def _gdbus(desktop, *args):
    result = desktop.run("gdbus", "call", "--session", *args)
    return result.stdout.strip() if result.returncode == 0 else None


def _running(desktop) -> bool:
    out = _gdbus(desktop, "--dest", "org.freedesktop.DBus", "--object-path", "/org/freedesktop/DBus",
                 "--method", "org.freedesktop.DBus.NameHasOwner", NAME)
    return out == "(true,)"


def _no_windows(desktop) -> bool:
    out = _gdbus(desktop, "--dest", NAME, "--object-path", "/org/freedesktop/FileManager1",
                 "--method", "org.freedesktop.DBus.Properties.Get",
                 "org.freedesktop.FileManager1", "OpenWindowsWithLocations")
    return out is not None and re.search(r"\{\s*\}", out) is not None


def _pid(desktop):
    out = _gdbus(desktop, "--dest", "org.freedesktop.DBus", "--object-path", "/org/freedesktop/DBus",
                 "--method", "org.freedesktop.DBus.GetConnectionUnixProcessID", NAME)
    match = re.search(r"uint32 (\d+)", out or "")
    return int(match.group(1)) if match else None


def _started(pid: int, proc: str):
    """When the process started, in seconds since the epoch, or None."""
    try:
        with open(f"{proc}/{pid}/stat") as f:
            fields = f.read().rsplit(")", 1)[1].split()
        with open(f"{proc}/stat") as f:
            boot = next(int(line.split()[1]) for line in f if line.startswith("btime "))
        return boot + int(fields[19]) / os.sysconf("SC_CLK_TCK")
    except (OSError, ValueError, IndexError, StopIteration):
        return None


def _disk(pid: int, proc: str):
    """What the process has read and written on disk, or None."""
    try:
        with open(f"{proc}/{pid}/io") as f:
            values = dict(line.split(":") for line in f if ":" in line)
        return int(values["read_bytes"]), int(values["write_bytes"])
    except (OSError, ValueError, KeyError):
        return None


def _changed(desktop):
    """When the stylesheets last changed, or None when there are none."""
    times = []
    for name in STYLESHEETS:
        try:
            times.append(os.stat(f"{desktop.config_dir}/gtk-4.0/{name}").st_mtime)
        except OSError:
            pass
    return max(times) if times else None


def refresh(desktop, proc="/proc", sleep=time.sleep) -> bool:
    """End a Nautilus with no window that has old stylesheets. True when it was ended."""
    changed = _changed(desktop)
    if changed is None or not _running(desktop) or not _no_windows(desktop):
        return False
    pid = _pid(desktop)
    started = _started(pid, proc) if pid else None
    if started is None or started >= changed:
        return False
    before = _disk(pid, proc)
    sleep(QUIET)
    if before is None or _disk(pid, proc) != before or not _no_windows(desktop):
        return False
    return _gdbus(desktop, "--dest", NAME, "--object-path", "/org/gnome/Nautilus",
                  "--method", "org.gtk.Actions.Activate", "kill", "[]", "{}") is not None
