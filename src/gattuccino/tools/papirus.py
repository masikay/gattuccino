"""Papirus, the icon theme, with the folders of the Catppuccin port,
https://github.com/catppuccin/papirus-folders, which are in the theme as
`folder-cat-FLAVOR-ACCENT-*.svg` (and `user-cat-...`) in `places` of each size, while a
symlink without the color in its name, `folder.svg`, says which of them is in use. The script
`papirus-folders -C cat-mocha-teal` moves those symlinks, and has to be root to do it when the
theme is in `/usr/share/icons`, where the package puts it.

So the symlinks are not moved there, and nothing in the theme of the system is changed:
a folder of the same name in the data folder of the person, `~/.local/share/icons/Papirus`
(and `Papirus-Dark`, `Papirus-Light`, when they are there) holds only the symlinks, each
pointing at the file of the theme of the system for the flavor and the accent in use, and the links
of the theme that lead to them, as it has them: `inode-directory` (what Nautilus asks for a hidden folder, or
one with no icon of its own, such as `repos`) is a link to `folder`, `folder-publicshare` (Public) one to
`folder-image-people`, and so on, in `places` and in the other kinds of icon (`mimetypes`, `apps`). An
icon is looked for in the folders of a theme in the order of the search path, the person's
first, so these are the ones that win, with no root and nothing else copied. The theme of
the system is what shows again when the tool is turned off. The overlay has no `index.theme`,
and the one of the system is the one in use.

The flavor is the one in use (Latte on the light style, the dark one on the dark style), and the
accent the one in use, so the folders follow both. GTK looks at the folders again only when
something asks it for an icon, so the applications that are open are made to, by setting the
icon theme to another Papirus for a moment and back. The icon theme in use is left as it was:
it is said when it is not one of Papirus.

A Papirus of the person's own in `~/.local/share/icons` or `~/.icons` (which `papirus-folders`
can change with no root) is left alone, and said.
"""

import os
import re
import time

from ..desktop import INTERFACE_SCHEMA
from . import Tool, header, is_ours, same_content

THEMES = ("Papirus", "Papirus-Dark", "Papirus-Light")
SIZES = ("22x22", "24x24", "32x32", "48x48", "64x64")
MARKER_FILE = ".gattuccino"
RELOAD_PAUSE = 0.4   # seconds the icon theme is another one, for the applications to notice
COLORS = re.compile(r"^folder-cat-(latte|frappe|macchiato|mocha)-([a-z]+)-documents\.svg$")


def color_name(flavor: str, accent: str) -> str:
    return f"cat-{flavor}-{accent}"


def places_files(color: str) -> re.Pattern:
    return re.compile(rf"^(folder|user)-{re.escape(color)}(-.+)?\.svg$")


class Papirus(Tool):
    name = "papirus"
    label = "Papirus with the Catppuccin folders"
    command = ""
    help = ("Theme the folders of the Papirus icon theme with Catppuccin, if the Catppuccin folders of "
            "papirus-folders are in it; they follow the flavor and the accent")

    def system_dirs(self, desktop) -> list:
        return [f"{d.rstrip('/')}/icons" for d in desktop.data_dirs]

    def system_theme(self, desktop, theme: str):
        """The folder of a theme in the folders of the system, with its `index.theme`."""
        for directory in self.system_dirs(desktop):
            path = f"{directory}/{theme}"
            if os.path.isfile(f"{path}/index.theme"):
                return path
        return None

    def own_dirs(self, desktop) -> list:
        return [f"{desktop.home}/.icons", desktop.icons_dir]

    def has_colors(self, desktop) -> bool:
        base = self.system_theme(desktop, "Papirus")
        if base is None:
            return False
        try:
            return any(COLORS.match(name) for name in os.listdir(f"{base}/48x48/places"))
        except OSError:
            return False

    def installed(self, desktop) -> bool:
        return self.has_colors(desktop)

    def overlay(self, desktop, theme: str) -> str:
        return f"{desktop.icons_dir}/{theme}"

    # --- What the overlay holds --------------------------------------------

    def links_in(self, folder: str, cache: dict) -> list:
        """[(name, what the link says)] for the relative links in a folder; a folder is read once, wherever the
        themes link to it from (Papirus-Dark and Papirus-Light have many of the folders of Papirus)."""
        key = os.path.realpath(folder)
        if key not in cache:
            found = []
            try:
                with os.scandir(folder) as entries:
                    for entry in entries:
                        if entry.is_symlink():
                            text = os.readlink(entry.path)
                            if not os.path.isabs(text):
                                found.append((entry.name, text))
            except OSError:
                pass
            cache[key] = found
        return cache[key]

    def wanted(self, system: str, color: str, cache: dict = None) -> dict:
        """{path in the overlay, relative to it: what the link says}: the folders of the color, which point at the
        files of the theme of the system, and the links of the theme that lead to them (`inode-directory` is
        `folder`, for a folder that has no icon of its own, such as a hidden one; `folder-publicshare` is
        another, and so on), which say what they say there, so that they lead to these."""
        cache = {} if cache is None else cache
        found, pattern = {}, places_files(color)
        by_target = {}   # where a link leads, in the theme: the links that lead there
        for size in SIZES:
            places = f"{system}/{size}/places"
            try:
                names = os.listdir(places)
            except OSError:
                continue
            for name in sorted(names):
                match = pattern.match(name)
                if not match:
                    continue
                target = os.path.realpath(f"{places}/{name}")
                if os.path.isfile(target):
                    found[f"{size}/places/{match.group(1)}{match.group(2) or ''}.svg"] = target
            try:
                contexts = sorted(os.listdir(f"{system}/{size}"))
            except OSError:
                continue
            for context in contexts:
                folder = f"{system}/{size}/{context}"
                if not os.path.isdir(folder):
                    continue
                for name, text in self.links_in(folder, cache):
                    by_target.setdefault(os.path.normpath(f"{size}/{context}/{text}"), []).append(
                        (f"{size}/{context}/{name}", text))

        # The links that lead to one of those, and the ones that lead to these, and so on
        queue = list(found)
        while queue:
            for relative, text in by_target.get(queue.pop(), ()):
                if relative not in found:
                    found[relative] = text
                    queue.append(relative)
        return found

    def sync(self, context):
        desktop = context.desktop
        papirus = self.system_theme(desktop, "Papirus")
        color = color_name(context.flavor, context.accent)
        if papirus is None or not self.has_colors(desktop):
            context.notes.append("The Catppuccin folders are not in the Papirus icon theme (they come with "
                                 "https://github.com/catppuccin/papirus-folders), so its folders are left as "
                                 "they are.")
            return
        if not os.path.isfile(f"{papirus}/48x48/places/folder-{color}-documents.svg"):
            context.notes.append(f"{color} is not among the Catppuccin folders of your Papirus, so they are left "
                                 "as they are.")
            return

        themed, changed, cache = [], False, {}
        for theme in THEMES:
            system = self.system_theme(desktop, theme)
            overlay = self.overlay(desktop, theme)
            if system is None:
                continue
            if os.path.lexists(overlay) and not is_ours(f"{overlay}/{MARKER_FILE}"):
                context.notes.append(f"{overlay} is yours, so the folders of {theme} are left as they are "
                                     "(papirus-folders can change them, with no root, in a folder of your own).")
                continue
            changed = self.write(system, overlay, theme, color, context, cache) or changed
            themed.append(theme)
        if themed:
            self.warn(context, themed)
        if changed:
            self.reload(desktop)

    def write(self, system, overlay, theme, color, context, cache):
        wanted = self.wanted(system, color, cache)
        os.makedirs(overlay, exist_ok=True)
        marker = f"{overlay}/{MARKER_FILE}"
        text = header("papirus folders", context.flavor, context.accent,
                      f"# The folders of {theme} that are {color}: links to the files of the theme of the system.\n")
        changed = False
        if not same_content(marker, text):
            with open(marker, "w", encoding="utf-8") as f:
                f.write(text)
            changed = True

        for relative, target in wanted.items():
            link = f"{overlay}/{relative}"
            os.makedirs(os.path.dirname(link), exist_ok=True)
            if os.path.islink(link) and os.readlink(link) == target:
                continue
            temporary = f"{link}.new"
            if os.path.lexists(temporary):
                os.remove(temporary)
            os.symlink(target, temporary)
            os.replace(temporary, link)   # an icon is never missing while the others are put in place
            changed = True
        # what was there for another color and is not in this one
        for size in SIZES:
            for folder, _, names in os.walk(f"{overlay}/{size}"):
                for name in names:
                    path = f"{folder}/{name}"
                    if os.path.relpath(path, overlay) not in wanted and (os.path.islink(path) or name.endswith(".new")):
                        os.remove(path)
                        changed = True
            for folder, _, _ in sorted(os.walk(f"{overlay}/{size}"), reverse=True):
                try:
                    os.rmdir(folder)
                except OSError:
                    pass
        # a size at 2x is a link to the size in the theme of the system, and has to be here too
        for size in SIZES:
            two = f"{system}/{size}@2x"
            if os.path.islink(two) and os.path.isdir(f"{overlay}/{size}") and not os.path.lexists(f"{overlay}/{size}@2x"):
                os.symlink(os.readlink(two), f"{overlay}/{size}@2x")
                changed = True
        return changed

    def reload(self, desktop):
        """Make the applications that are open look at the icons again. GTK looks at the folders of a theme only
        when something asks it for an icon, and not before a few seconds have passed, so a window that is open, and
        Nautilus, which stays running with no window, keep the colors they have until they are started again.
        What makes them all load the theme again is a change of the icon theme: it is another one for a moment."""
        current = desktop.gsettings_get(INTERFACE_SCHEMA, "icon-theme")
        if current not in THEMES:
            return
        other = next((t for t in THEMES if t != current and self.system_theme(desktop, t)), "Adwaita")
        if not desktop.gsettings_set(INTERFACE_SCHEMA, "icon-theme", other):
            return
        try:
            time.sleep(RELOAD_PAUSE)
        finally:
            desktop.gsettings_set(INTERFACE_SCHEMA, "icon-theme", current)

    def warn(self, context, themed):
        desktop = context.desktop
        icon_theme = desktop.gsettings_get("org.gnome.desktop.interface", "icon-theme")
        if icon_theme and icon_theme not in THEMES:
            context.notes.append(f"Your icon theme is {icon_theme}, and only the folders of {', '.join(THEMES)} "
                                 "follow the flavor and the accent: change it in Settings > Appearance or with "
                                 "`gsettings set org.gnome.desktop.interface icon-theme Papirus`.")

    def remove(self, context):
        desktop = context.desktop
        removed = False
        for theme in THEMES:
            overlay = self.overlay(desktop, theme)
            if not is_ours(f"{overlay}/{MARKER_FILE}"):
                continue
            removed = True
            for size in SIZES:
                if os.path.islink(f"{overlay}/{size}@2x"):
                    os.remove(f"{overlay}/{size}@2x")
                for folder, _, names in os.walk(f"{overlay}/{size}"):
                    for name in names:
                        path = f"{folder}/{name}"
                        if os.path.islink(path) or name.endswith(".new"):
                            os.remove(path)
                # folders that are empty now go; one with a file of the person's own in it stays
                for folder, _, _ in sorted(os.walk(f"{overlay}/{size}"), reverse=True):
                    try:
                        os.rmdir(folder)
                    except OSError:
                        pass
            os.remove(f"{overlay}/{MARKER_FILE}")
            try:
                os.rmdir(overlay)
            except OSError:
                pass
        if removed:
            self.reload(desktop)
