"""The tools in a terminal, themed in step with the flavor and the accent, run for real in a throwaway home."""

import json
import os
import plistlib
import re
import shutil
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ElementTree

from gattuccino import palette, preferences as prefs, tools
from gattuccino.desktop import Desktop
from gattuccino.tools import bat, btop, claude_code, eza, fzf, ghostty, gnome_text_editor, is_ours, lazygit, lazyvim, papirus, ptyxis, starship

from .support import FakeHome

INTERFACE = "org.gnome.desktop.interface"
ACCENT_SCHEMA = "org.gnome.shell.extensions.gattuccino-accent"
COMMANDS = ("gsettings", "gnome-extensions", "flatpak", "gnome-shell", "glib-compile-schemas", "eza", "fzf", "btop", "ghostty", "ptyxis", "bat", "gnome-text-editor", "claude", "starship", "lazygit", "nvim", "dircolors", "gdbus", "systemctl")


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def official(flavor, accent):
    return read(eza.theme_file(flavor, accent))


class RegistryTest(unittest.TestCase):
    def test_every_tool_is_a_preference_with_the_words_of_the_tool(self):
        for tool in tools.all_tools():
            self.assertIn(tool.preference, prefs.SPECS)
            self.assertEqual(prefs.SPECS[tool.preference].help, tool.help)
        group = dict(prefs.GROUPS)["Tools"]
        self.assertEqual(sorted(group), sorted(tools.preference_names()))

    def test_every_flavor_and_accent_has_the_official_theme_of_eza(self):
        for flavor in (palette.LIGHT_FLAVOR, *palette.DARK_FLAVORS):
            for accent in palette.ACCENTS:
                self.assertTrue(os.path.isfile(eza.theme_file(flavor, accent)), (flavor, accent))

    def test_every_flavor_has_the_official_theme_of_btop(self):
        for flavor in (palette.LIGHT_FLAVOR, *palette.DARK_FLAVORS):
            self.assertTrue(os.path.isfile(btop.theme_file(flavor)), flavor)

    def test_every_flavor_has_the_colors_of_the_official_port_for_ptyxis_to_take(self):
        for flavor in (palette.LIGHT_FLAVOR, *palette.DARK_FLAVORS):
            colors = ptyxis.colors(flavor)
            self.assertEqual(sorted(k for k in colors if k.startswith("color")), sorted(f"color{n}" for n in range(16)))
            self.assertTrue({"background", "foreground", "cursor-color", "cursor-text"} <= set(colors), flavor)

    def test_every_flavor_and_accent_has_the_official_theme_of_lazygit(self):
        for flavor in (palette.LIGHT_FLAVOR, *palette.DARK_FLAVORS):
            for accent in palette.ACCENTS:
                self.assertTrue(os.path.isfile(lazygit.theme_file(flavor, accent)), (flavor, accent))

    def test_every_flavor_has_the_official_theme_of_bat(self):
        for flavor in (palette.LIGHT_FLAVOR, *palette.DARK_FLAVORS):
            self.assertTrue(os.path.isfile(bat.theme_file(flavor)), flavor)

    def test_an_xml_file_is_ours_by_the_line_after_its_declaration(self):
        with tempfile.TemporaryDirectory() as folder:
            path = f"{folder}/theme.tmTheme"
            with open(path, "w") as f:
                f.write('<?xml version="1.0"?>\n<!-- gattuccino: bat theme -->\n<plist/>\n')
            self.assertTrue(tools.is_ours(path))
            with open(path, "w") as f:
                f.write('<?xml version="1.0"?>\n<plist/>\n')
            self.assertFalse(tools.is_ours(path))

    def test_every_flavor_has_the_official_scheme_of_gnome_text_editor(self):
        for flavor in (palette.LIGHT_FLAVOR, *palette.DARK_FLAVORS):
            self.assertTrue(os.path.isfile(gnome_text_editor.theme_file(flavor)), flavor)

    def test_every_flavor_has_the_official_theme_of_ghostty(self):
        for flavor in (palette.LIGHT_FLAVOR, *palette.DARK_FLAVORS):
            self.assertTrue(os.path.isfile(ghostty.theme_file(flavor)), flavor)

    def test_every_flavor_has_the_official_theme_of_fzf(self):
        for flavor in (palette.LIGHT_FLAVOR, *palette.DARK_FLAVORS):
            self.assertTrue(os.path.isfile(fzf.theme_file(flavor)), flavor)

    def test_a_tool_that_is_not_there_is_not_asked_about(self):
        desktop = Desktop(environment={"HOME": "/nonexistent", "PATH": "/nonexistent"})
        self.assertFalse(tools.installed("tool_eza", desktop))
        self.assertTrue(tools.installed("flavor", desktop))   # anything that is not a tool


class DircolorsTest(unittest.TestCase):
    def setUp(self):
        self.home = FakeHome(commands=COMMANDS)
        self.addCleanup(self.home.close)
        self.home.env["TERM"] = "xterm-256color"
        self.path = f"{self.home.home}/.dircolors"

    def configure(self, *args):
        return self.home.ok("configure", "--no-shell-theme", "--no-gtk-theme", *args)

    def ls_colors(self):
        """What the real dircolors makes of the file, as a dict."""
        real = shutil.which("dircolors", path="/usr/bin:/bin")
        if real is None:
            self.skipTest("dircolors is not installed")
        out = subprocess.run([real, "-b", self.path], capture_output=True, text=True, check=True,
                             env={"TERM": "xterm-256color"})
        self.assertEqual(out.stderr, "")
        value = out.stdout.split("'")[1]
        return dict(entry.split("=", 1) for entry in value.split(":") if entry)

    def test_folders_are_in_the_accent_of_the_flavor_in_use(self):
        self.configure("--tool-dircolors")                 # light style: Latte; accent teal
        self.assertTrue(self.home.read(self.path).startswith("# gattuccino: dircolors (flavor=latte, accent=teal)"))
        colors = self.ls_colors()
        self.assertEqual(colors["di"], "01;38;2;23;146;153")        # Latte teal, #179299
        self.assertEqual(colors["ex"], "01;38;2;64;160;43")         # Latte green
        self.assertIn("*.zip", colors)

    def test_it_follows_the_style_and_the_accent(self):
        self.configure("--tool-dircolors", "--flavor", "mocha")
        self.home.set_setting(INTERFACE, "color-scheme", "prefer-dark")
        self.home.set_setting(INTERFACE, "accent-color", "pink")
        self.home.ok("sync")
        self.assertIn("flavor=mocha, accent=pink", self.home.read(self.path))
        self.assertEqual(self.ls_colors()["di"], "01;38;2;245;194;231")   # Mocha pink, #f5c2e7

    def test_a_file_of_ones_own_is_kept_and_put_back(self):
        with open(self.path, "w") as f:
            f.write("DIR 01;34\n")
        self.configure("--tool-dircolors")
        self.assertEqual(self.home.read(f"{self.path}.before-gattuccino"), "DIR 01;34\n")
        self.configure("--no-tool-dircolors")
        self.assertEqual(self.home.read(self.path), "DIR 01;34\n")

    def test_a_file_read_before_it_is_named(self):
        with open(f"{self.home.home}/.dir_colors", "w") as f:
            f.write("DIR 01;34\n")
        out = self.configure("--tool-dircolors")
        self.assertIn(".dir_colors is read before", out)

    def test_eza_says_nothing_of_ls_colors_that_come_from_it(self):
        self.home.env["LS_COLORS"] = "rs=0:di=01;38;2;23;146;153"
        out = self.configure("--tool-dircolors", "--tool-eza")
        self.assertNotIn("LS_COLORS is set in your shell", out)


class EzaTest(unittest.TestCase):
    def setUp(self):
        self.home = FakeHome(commands=COMMANDS)
        self.addCleanup(self.home.close)
        self.theme = f"{self.home.config}/eza/theme.yml"

    def configure(self, *args):
        return self.home.ok("configure", "--no-shell-theme", "--no-gtk-theme", *args)

    def test_it_is_themed_with_the_official_theme_of_the_flavor_and_accent_in_use(self):
        # the light style is Latte, and the accent picked in Settings is teal
        self.configure("--tool-eza")
        text = self.home.read(self.theme)
        first, rest = text.split("\n", 1)
        self.assertEqual(first, "# gattuccino: eza theme (flavor=latte, accent=teal)")
        self.assertTrue(text.endswith(official("latte", "teal")))          # the official file, unchanged

    def test_it_follows_the_style_and_the_accent_as_they_are_changed_in_settings(self):
        self.configure("--tool-eza", "--flavor", "frappe")
        self.home.set_setting(INTERFACE, "color-scheme", "prefer-dark")
        self.home.set_setting(INTERFACE, "accent-color", "pink")
        self.home.ok("sync")                                               # what the extension runs
        text = self.home.read(self.theme)
        self.assertTrue(text.startswith("# gattuccino: eza theme (flavor=frappe, accent=pink)"))
        self.assertTrue(text.endswith(official("frappe", "pink")))

        self.home.set_setting(INTERFACE, "color-scheme", "default")
        self.home.ok("sync")
        self.assertIn("flavor=latte, accent=pink", self.home.read(self.theme))

    # eza gives LS_COLORS priority over its theme, kind by kind: folders stay blue
    def test_it_says_when_ls_colors_is_set_in_the_shell_and_what_that_does_to_the_theme(self):
        self.home.env["LS_COLORS"] = "rs=0:di=01;34:ln=01;36:ex=01;32:*.tar=01;31"
        out = self.configure("--tool-eza")
        self.assertIn("LS_COLORS is set in your shell", out)
        self.assertIn("folders, symlinks, executables", out)
        self.assertIn("`LS_COLORS= eza`", out)
        self.assertTrue(os.path.exists(self.theme))                        # the theme is written all the same

    def test_it_says_nothing_when_ls_colors_has_nothing_to_say_about_what_the_theme_colors(self):
        self.home.env["LS_COLORS"] = "rs=0:*.tar=01;31"
        self.assertNotIn("LS_COLORS is set in your shell", self.configure("--tool-eza"))
        del self.home.env["LS_COLORS"]
        self.assertNotIn("LS_COLORS is set in your shell", self.configure("--tool-eza"))

    def test_a_fixed_accent_stays(self):
        self.configure("--tool-eza", "--accent", "peach")
        self.home.set_setting(INTERFACE, "accent-color", "blue")
        self.home.ok("sync")
        self.assertIn("accent=peach", self.home.read(self.theme))

    def test_a_theme_of_ones_own_is_kept_and_put_back(self):
        os.makedirs(os.path.dirname(self.theme))
        with open(self.theme, "w") as f:
            f.write("colourful: false\n")
        out = self.configure("--tool-eza")
        self.assertIn("kept as theme.yml.before-gattuccino", out)
        self.assertEqual(self.home.read(self.theme + ".before-gattuccino"), "colourful: false\n")

        self.configure("--no-tool-eza")
        self.assertEqual(self.home.read(self.theme), "colourful: false\n")
        self.assertFalse(os.path.exists(self.theme + ".before-gattuccino"))

    def test_a_symlink_into_a_dotfiles_repository_is_moved_aside_and_never_written_through(self):
        repository = f"{self.home.home}/dotfiles"
        os.makedirs(repository)
        target = f"{repository}/theme.yml"
        with open(target, "w") as f:
            f.write("colourful: false\n")
        os.makedirs(os.path.dirname(self.theme))
        os.symlink(target, self.theme)

        self.configure("--tool-eza")
        self.assertFalse(os.path.islink(self.theme))                       # a file of ours now
        self.assertEqual(self.home.read(target), "colourful: false\n")    # the repository untouched
        self.assertTrue(os.path.islink(self.theme + ".before-gattuccino"))

        self.home.ok("sync")                                               # and again: still untouched
        self.assertEqual(self.home.read(target), "colourful: false\n")

        self.configure("--no-tool-eza")
        self.assertTrue(os.path.islink(self.theme))                        # the link is back, as it was
        self.assertEqual(os.readlink(self.theme), target)

    def test_turning_it_off_and_uninstall_take_it_away_and_leave_the_file_of_a_person_alone(self):
        self.configure("--tool-eza")
        self.assertTrue(os.path.exists(self.theme))
        self.configure("--no-tool-eza")
        self.assertFalse(os.path.exists(self.theme))

        # a file that is not ours is never removed, not by being off, not by uninstall
        with open(self.theme, "w") as f:
            f.write("colourful: false\n")
        self.configure("--no-tool-eza")
        self.home.ok("uninstall")
        self.assertEqual(self.home.read(self.theme), "colourful: false\n")

        self.configure("--tool-eza")
        self.home.ok("uninstall")
        self.assertEqual(self.home.read(self.theme), "colourful: false\n")   # its own, put back

    def test_the_extension_is_told_what_to_run_only_while_a_tool_is_wanted(self):
        self.home.ok("configure", "--no-shell-theme", "--tool-eza", "--apply")
        command = self.home.settings(ACCENT_SCHEMA, "sync-command")
        self.assertTrue(command.endswith("/gattuccino"), command)
        self.assertTrue(os.path.isfile(command))

        self.home.ok("configure", "--no-tool-eza")          # still wanted, for a Nautilus left with old stylesheets
        self.assertTrue(self.home.settings(ACCENT_SCHEMA, "sync-command").endswith("/gattuccino"))
        self.home.ok("configure", "--no-gtk-theme")
        self.assertEqual(self.home.settings(ACCENT_SCHEMA, "sync-command"), "")

    def test_nothing_is_written_for_a_tool_that_is_not_wanted(self):
        self.configure("--flavor", "frappe")
        self.home.ok("sync")
        self.assertFalse(os.path.exists(self.theme))


class FzfTest(unittest.TestCase):
    def setUp(self):
        self.home = FakeHome(commands=COMMANDS)
        self.addCleanup(self.home.close)
        self.options = f"{self.home.config}/fzf/gattuccino.rc"
        self.environment = f"{self.home.config}/environment.d/60-gattuccino-fzf.conf"
        # what a person's shell has, which the notes are about
        for name in ("FZF_DEFAULT_OPTS", "FZF_DEFAULT_OPTS_FILE"):
            self.home.env.pop(name, None)

    def configure(self, *args):
        return self.home.ok("configure", "--no-shell-theme", "--no-gtk-theme", *args)

    def test_the_accent_is_the_prompt_and_the_pointer_and_all_the_rest_is_the_official_port(self):
        theme = read(fzf.theme_file("mocha"))
        changed = fzf.with_accent(theme, palette.color("mocha", "teal"))
        self.assertEqual(changed.count("#94E2D5"), 2)
        self.assertIn("pointer:#94E2D5", changed)
        self.assertIn("prompt:#94E2D5", changed)
        # nothing else is touched: the same words, but for the two colors
        words = lambda text: sorted(w for w in text.split() if "pointer" not in w and "prompt" not in w)  # noqa: E731
        self.assertEqual(words(theme), words(changed))

    def test_the_options_file_is_the_official_theme_with_the_accent_and_environment_d_points_at_it(self):
        # the light style is Latte, and the accent picked in Settings is teal
        self.configure("--tool-fzf")
        text = self.home.read(self.options)
        self.assertTrue(text.startswith("# gattuccino: fzf theme (flavor=latte, accent=teal)\n"))
        official = read(fzf.theme_file("latte"))
        self.assertTrue(text.endswith(fzf.with_accent(official, palette.color("latte", "teal"))))

        environment = self.home.read(self.environment)
        self.assertTrue(environment.startswith("# gattuccino: fzf options file"))
        self.assertIn(f"\nFZF_DEFAULT_OPTS_FILE={self.options}\n", environment)

    def test_it_follows_the_style_and_the_accent_as_they_are_changed_in_settings(self):
        self.configure("--tool-fzf", "--flavor", "macchiato")
        self.home.set_setting(INTERFACE, "color-scheme", "prefer-dark")
        self.home.set_setting(INTERFACE, "accent-color", "pink")
        self.home.ok("sync")
        text = self.home.read(self.options)
        self.assertIn("flavor=macchiato, accent=pink", text)
        self.assertIn(f"prompt:{palette.color('macchiato', 'pink').upper()}", text)
        self.assertIn("bg:#24273A", text)                                  # the flavor's own colors

    def test_turning_it_off_takes_both_files_away_and_leaves_the_files_of_a_person_alone(self):
        self.configure("--tool-fzf")
        self.configure("--no-tool-fzf")
        self.assertFalse(os.path.exists(self.options))
        self.assertFalse(os.path.exists(self.environment))

        os.makedirs(os.path.dirname(self.environment), exist_ok=True)
        with open(self.environment, "w") as f:
            f.write("MINE=1\n")
        out = self.configure("--tool-fzf")
        self.assertIn("kept as 60-gattuccino-fzf.conf.before-gattuccino", out)
        self.configure("--no-tool-fzf")
        self.assertEqual(self.home.read(self.environment), "MINE=1\n")

    def test_it_says_to_log_in_again_until_the_variable_is_there(self):
        self.assertIn("log out and back in", self.configure("--tool-fzf"))
        self.home.env["FZF_DEFAULT_OPTS_FILE"] = self.options              # after the login
        self.assertNotIn("log out and back in", self.configure("--tool-fzf"))

    def test_a_shell_that_still_has_the_variable_does_not_find_a_file_missing_until_the_next_login(self):
        # fzf stops with an error for an options file that is not there
        self.configure("--tool-fzf")
        self.home.env["FZF_DEFAULT_OPTS_FILE"] = self.options              # a shell of the session, after the login
        self.configure("--no-tool-fzf")
        self.assertTrue(os.path.exists(self.options))                      # kept, with nothing in it
        self.assertNotIn("--color", self.home.read(self.options))
        self.assertFalse(os.path.exists(self.environment))

        del self.home.env["FZF_DEFAULT_OPTS_FILE"]                         # the next login
        self.home.ok("sync")
        self.assertFalse(os.path.exists(self.options))

    def test_systemd_is_asked_to_read_the_file_again_once_it_is_written_and_once_it_is_gone(self):
        # a user manager that was kept running (logging back in within ten seconds) never saw it
        self.configure("--tool-fzf")
        self.assertEqual(self.home.log().count("systemctl --user daemon-reload"), 1)
        self.configure("--tool-fzf")                                       # as it is: nothing to ask
        self.assertEqual(self.home.log().count("systemctl --user daemon-reload"), 1)
        self.configure("--no-tool-fzf")
        self.assertEqual(self.home.log().count("systemctl --user daemon-reload"), 2)

    def test_it_says_when_the_colors_of_the_shell_win(self):
        self.home.env["FZF_DEFAULT_OPTS"] = "--height=60% --color=bg+:#313244"
        out = self.configure("--tool-fzf")
        self.assertIn("has --color in it", out)
        self.assertTrue(os.path.exists(self.options))                      # written all the same

        self.home.env["FZF_DEFAULT_OPTS"] = "--height=60% --layout=reverse"
        self.assertNotIn("has --color in it", self.configure("--tool-fzf"))

    def test_it_says_when_fzf_is_too_old_to_read_the_file(self):
        self.home.env["FAKE_FZF_VERSION"] = "0.57.0"
        self.assertIn("older than 0.58", self.configure("--tool-fzf"))
        self.home.env["FAKE_FZF_VERSION"] = "0.58.0"
        self.assertNotIn("older than 0.58", self.configure("--tool-fzf"))


class BtopTest(unittest.TestCase):
    CONF = (
        '#? Config file for btop v.1.4.7\n\n#* Name of a theme\n'
        'color_theme = "/home/u/.config/btop/themes/catppuccin_mocha.theme"\n\ntheme_background = true\n'
        'truecolor = true\n')

    def setUp(self):
        self.home = FakeHome(commands=COMMANDS)
        self.addCleanup(self.home.close)
        self.theme = f"{self.home.config}/btop/themes/gattuccino.theme"
        self.conf = f"{self.home.config}/btop/btop.conf"

    def configure(self, *args):
        return self.home.ok("configure", "--no-shell-theme", "--no-gtk-theme", *args)

    def put_conf(self, text):
        os.makedirs(os.path.dirname(self.conf), exist_ok=True)
        with open(self.conf, "w") as f:
            f.write(text)

    def test_the_accent_is_the_highlighted_keys_and_the_selected_line_and_all_the_rest_is_the_official_port(self):
        theme = read(btop.theme_file("mocha"))
        changed = btop.with_accent(theme, palette.color("mocha", "teal"))
        self.assertIn('theme[hi_fg]="#94e2d5"', changed)
        self.assertIn('theme[selected_fg]="#94e2d5"', changed)
        before = [line for line in theme.splitlines() if "hi_fg" not in line and "selected_fg" not in line]
        after = [line for line in changed.splitlines() if "hi_fg" not in line and "selected_fg" not in line]
        self.assertEqual(before, after)

    def test_it_writes_the_theme_and_makes_a_btop_conf_that_asks_for_it_when_there_is_none(self):
        # the light style is Latte, and the accent picked in Settings is teal
        self.configure("--tool-btop")
        text = self.home.read(self.theme)
        self.assertTrue(text.startswith("# gattuccino: btop theme (flavor=latte, accent=teal)\n"))
        self.assertIn(f'theme[hi_fg]="{palette.color("latte", "teal")}"', text)
        self.assertIn('theme[main_bg]="#eff1f5"', text)                    # the flavor's own colors
        self.assertEqual(self.home.read(self.conf), 'color_theme = "gattuccino"\n')

        self.configure("--no-tool-btop")                                   # a file that was only this line
        self.assertFalse(os.path.exists(self.theme))
        self.assertFalse(os.path.exists(self.conf))

    def test_only_the_color_theme_line_of_a_btop_conf_is_touched_and_it_is_put_back(self):
        self.put_conf(self.CONF)
        out = self.configure("--tool-btop")
        self.assertIn('btop.conf had color_theme = "/home/u/.config/btop/themes/catppuccin_mocha.theme"', out)
        self.assertEqual(self.home.read(self.conf), self.CONF.replace(
            '"/home/u/.config/btop/themes/catppuccin_mocha.theme"', '"gattuccino"'))

        # btop writes its file back with a setting changed: the theme is still asked for, and still put back
        self.put_conf(self.home.read(self.conf).replace("truecolor = true", "truecolor = false"))
        self.home.ok("sync")
        self.configure("--no-tool-btop")
        self.assertEqual(self.home.read(self.conf), self.CONF.replace("truecolor = true", "truecolor = false"))
        self.assertFalse(os.path.exists(self.theme))

    def test_a_btop_conf_without_the_line_gets_it_and_loses_it(self):
        self.put_conf("theme_background = true\n")
        self.configure("--tool-btop")
        self.assertEqual(self.home.read(self.conf), 'theme_background = true\ncolor_theme = "gattuccino"\n')
        self.configure("--no-tool-btop")
        self.assertEqual(self.home.read(self.conf), "theme_background = true\n")

    def test_it_follows_the_style_and_the_accent_and_leaves_btop_conf_alone_once_it_asks_for_the_theme(self):
        self.put_conf(self.CONF)
        self.configure("--tool-btop", "--flavor", "macchiato")
        asked = self.home.read(self.conf)
        self.home.set_setting(INTERFACE, "color-scheme", "prefer-dark")
        self.home.set_setting(INTERFACE, "accent-color", "pink")
        self.home.ok("sync")
        self.assertIn("flavor=macchiato, accent=pink", self.home.read(self.theme))
        self.assertIn('theme[main_bg]="#24273a"', self.home.read(self.theme))
        self.assertEqual(self.home.read(self.conf), asked)

    def test_a_btop_conf_that_is_a_symlink_is_never_written_through(self):
        repository = f"{self.home.home}/dotfiles"
        os.makedirs(repository)
        with open(f"{repository}/btop.conf", "w") as f:
            f.write(self.CONF)
        os.makedirs(os.path.dirname(self.conf))
        os.symlink(f"{repository}/btop.conf", self.conf)

        out = self.configure("--tool-btop")
        self.assertIn("is a symlink, so it is not edited", out)
        self.assertIn('color_theme = "gattuccino"', out)                   # what to put in it
        self.assertEqual(self.home.read(f"{repository}/btop.conf"), self.CONF)
        self.assertTrue(os.path.islink(self.conf))
        self.assertTrue(os.path.exists(self.theme))                        # the theme is there for it

        self.configure("--no-tool-btop")
        self.assertEqual(self.home.read(f"{repository}/btop.conf"), self.CONF)
        self.assertFalse(os.path.exists(self.theme))

    def test_uninstall_puts_the_color_theme_back(self):
        self.put_conf(self.CONF)
        self.configure("--tool-btop")
        self.home.ok("uninstall")
        self.assertEqual(self.home.read(self.conf), self.CONF)
        self.assertFalse(os.path.exists(self.theme))


class GhosttyTest(unittest.TestCase):
    CONFIG = "theme = catppuccin-mocha.conf\nbackground-opacity = 0.9\nwindow-width = 120\n"

    def setUp(self):
        self.home = FakeHome(commands=COMMANDS)
        self.addCleanup(self.home.close)
        self.folder = f"{self.home.config}/ghostty"
        self.config = f"{self.folder}/config.ghostty"
        self.include = f"{self.folder}/gattuccino"
        self.light, self.dark = f"{self.folder}/themes/gattuccino-light", f"{self.folder}/themes/gattuccino-dark"

    def configure(self, *args):
        return self.home.ok("configure", "--no-shell-theme", "--no-gtk-theme", *args)

    def put_config(self, text):
        os.makedirs(self.folder, exist_ok=True)
        with open(self.config, "w") as f:
            f.write(text)

    def test_only_the_cursor_takes_the_accent_and_all_the_rest_is_the_official_port(self):
        theme = read(ghostty.theme_file("mocha"))
        changed = ghostty.with_accent(theme, palette.color("mocha", "teal"))
        self.assertIn("cursor-color = 94e2d5", changed)
        words = lambda text: [line for line in text.splitlines() if not line.startswith("cursor-color")]  # noqa: E731
        self.assertEqual(words(theme), words(changed))

    def test_both_styles_are_written_at_once_for_ghostty_to_follow_the_desktop_by_itself(self):
        # Latte for the light style, the dark flavor chosen for the dark one; the accent picked in Settings is teal
        self.configure("--tool-ghostty", "--flavor", "frappe")
        light, dark = self.home.read(self.light), self.home.read(self.dark)
        self.assertTrue(light.startswith("# gattuccino: ghostty theme, light (flavor=latte, accent=teal)\n"))
        self.assertTrue(dark.startswith("# gattuccino: ghostty theme, dark (flavor=frappe, accent=teal)\n"))
        self.assertTrue(light.endswith(ghostty.with_accent(read(ghostty.theme_file("latte")),
                                                           palette.color("latte", "teal"))))
        self.assertTrue(dark.endswith(ghostty.with_accent(read(ghostty.theme_file("frappe")),
                                                          palette.color("frappe", "teal"))))
        self.assertIn("theme = light:gattuccino-light,dark:gattuccino-dark\n", self.home.read(self.include))

    def test_a_configuration_is_made_when_there_is_none_and_taken_away_again(self):
        self.configure("--tool-ghostty")
        self.assertEqual(self.home.read(self.config).splitlines()[1], "config-file = ?gattuccino")
        self.configure("--no-tool-ghostty")
        for path in (self.config, self.include, self.light, self.dark):
            self.assertFalse(os.path.exists(path), path)

    def test_one_line_is_added_to_a_configuration_of_ones_own_and_only_that_is_taken_away(self):
        self.put_config(self.CONFIG)
        out = self.configure("--tool-ghostty")
        self.assertIn("Your own `theme` in the configuration of Ghostty stays", out)
        text = self.home.read(self.config)
        self.assertTrue(text.startswith(self.CONFIG))                       # all of it is as it was
        self.assertTrue(text.endswith("config-file = ?gattuccino\n"))

        before = text
        self.home.ok("sync")                                                # once, not every time
        self.assertEqual(self.home.read(self.config), before)

        self.configure("--no-tool-ghostty")
        self.assertEqual(self.home.read(self.config), self.CONFIG)

    def test_the_style_changes_nothing_but_the_accent_changes_the_cursor(self):
        self.configure("--tool-ghostty")
        before = (self.home.read(self.light), self.home.read(self.dark))
        self.home.set_setting(INTERFACE, "color-scheme", "prefer-dark")
        self.home.ok("sync")                                                # Ghostty follows the desktop itself
        self.assertEqual((self.home.read(self.light), self.home.read(self.dark)), before)

        self.home.set_setting(INTERFACE, "accent-color", "pink")
        self.home.ok("sync")
        self.assertIn(f"cursor-color = {palette.color('latte', 'pink').lstrip('#')}", self.home.read(self.light))
        self.assertIn(f"cursor-color = {palette.color('mocha', 'pink').lstrip('#')}", self.home.read(self.dark))

    def test_a_configuration_that_is_a_symlink_is_never_written_through(self):
        repository = f"{self.home.home}/dotfiles"
        os.makedirs(repository)
        with open(f"{repository}/config.ghostty", "w") as f:
            f.write(self.CONFIG)
        os.makedirs(self.folder)
        os.symlink(f"{repository}/config.ghostty", self.config)

        out = self.configure("--tool-ghostty")
        self.assertIn("is a symlink, so it is not edited", out)
        self.assertIn("config-file = ?gattuccino", out)                     # what to put in it
        self.assertEqual(self.home.read(f"{repository}/config.ghostty"), self.CONFIG)
        self.assertTrue(os.path.exists(self.light))

    def test_a_ghostty_that_is_running_is_asked_to_read_its_configuration_again_and_one_that_is_not_is_left_alone(self):
        # asking one that is not there starts it, with no window: it is looked for first
        self.configure("--tool-ghostty")
        log = self.home.log()
        self.assertIn("NameHasOwner", log)
        self.assertNotIn("reload-config", log)

        self.home.env["FAKE_GHOSTTY_RUNNING"] = "1"
        self.home.ok("sync")                                                # nothing has changed: no call
        self.assertNotIn("reload-config", self.home.log())
        self.home.set_setting(INTERFACE, "accent-color", "pink")
        self.home.ok("sync")
        self.assertIn("org.gtk.Actions.Activate reload-config", self.home.log())

    def test_uninstall_puts_everything_back(self):
        self.put_config(self.CONFIG)
        self.configure("--tool-ghostty")
        self.home.ok("uninstall")
        self.assertEqual(self.home.read(self.config), self.CONFIG)
        for path in (self.include, self.light, self.dark):
            self.assertFalse(os.path.exists(path), path)


class PtyxisTest(unittest.TestCase):
    SCHEMA = "org.gnome.Ptyxis"
    PROFILES = ("aaaa1111", "bbbb2222")

    def setUp(self):
        self.home = FakeHome(commands=COMMANDS)
        self.addCleanup(self.home.close)
        self.palette = f"{self.home.data}/org.gnome.Ptyxis/palettes/Gattuccino.palette"
        # two profiles, with palettes of their own, as Ptyxis keeps them
        store = json.loads(self.home.read(self.home._files["gsettings.json"]))
        store[self.SCHEMA] = {"profile-uuids": list(self.PROFILES), "interface-style": "system"}
        store[self.profile("aaaa1111")] = {"palette": "Catppuccin Mocha"}
        store[self.profile("bbbb2222")] = {"palette": "Linux"}
        self.home.write_settings(store)

    def profile(self, uuid):
        return f"org.gnome.Ptyxis.Profile:/org/gnome/Ptyxis/Profiles/{uuid}/"

    def palettes(self):
        return [self.home.settings(self.profile(uuid), "palette") for uuid in self.PROFILES]

    def configure(self, *args):
        return self.home.ok("configure", "--no-shell-theme", "--no-gtk-theme", *args)

    def test_the_palette_has_latte_for_light_and_the_dark_flavor_for_dark_and_the_accent_for_the_cursor(self):
        self.configure("--tool-ptyxis", "--flavor", "macchiato")
        text = self.home.read(self.palette)
        self.assertTrue(text.startswith("# gattuccino: ptyxis palette (flavor=latte and macchiato, accent=teal)\n"))

        try:   # as Ptyxis reads it
            from gi.repository import GLib
        except ImportError:
            GLib = None
        if GLib is not None:
            keys = GLib.KeyFile()
            keys.load_from_data(text, len(text), GLib.KeyFileFlags.NONE)
            self.assertEqual(keys.get_string("Palette", "Name"), "Gattuccino")
            for section, flavor in (("Light", "latte"), ("Dark", "macchiato")):
                required = ["Foreground", "Background", *[f"Color{n}" for n in range(16)]]
                for key in required:
                    self.assertTrue(keys.get_string(section, key).startswith("#"), (section, key))
                self.assertEqual(keys.get_string(section, "Cursor"), palette.color(flavor, "teal").lower())
                self.assertEqual(keys.get_string(section, "Background"), palette.color(flavor, "base").lower())
                self.assertEqual(keys.get_string(section, "Color1"), palette.color(flavor, "red").lower())

    def test_the_profiles_are_pointed_at_it_and_get_back_what_they_had(self):
        self.configure("--tool-ptyxis")
        self.assertEqual(self.palettes(), ["Gattuccino", "Gattuccino"])
        self.home.ok("sync")                                                # again: what they had is not lost
        self.configure("--no-tool-ptyxis")
        self.assertEqual(self.palettes(), ["Catppuccin Mocha", "Linux"])
        self.assertFalse(os.path.exists(self.palette))

    def test_a_profile_that_was_changed_to_another_palette_since_is_left_alone_when_it_is_turned_off(self):
        self.configure("--tool-ptyxis")
        self.home.set_setting(self.profile("bbbb2222"), "palette", "Nord")   # chosen by hand
        self.configure("--no-tool-ptyxis")
        self.assertEqual(self.palettes(), ["Catppuccin Mocha", "Nord"])

    def test_it_follows_the_accent(self):
        self.configure("--tool-ptyxis")
        self.home.set_setting(INTERFACE, "accent-color", "pink")
        self.home.ok("sync")
        self.assertIn(f"Cursor={palette.color('latte', 'pink').lower()}", self.home.read(self.palette))
        self.assertIn(f"Cursor={palette.color('mocha', 'pink').lower()}", self.home.read(self.palette))

    def test_it_says_when_ptyxis_is_kept_in_one_style(self):
        self.home.set_setting(self.SCHEMA, "interface-style", "dark")
        out = self.configure("--tool-ptyxis")
        self.assertIn("Ptyxis is set to stay dark", out)
        self.assertIn("interface-style system", out)
        self.home.set_setting(self.SCHEMA, "interface-style", "system")
        self.assertNotIn("Ptyxis is set to stay", self.configure("--tool-ptyxis"))

    def test_uninstall_puts_everything_back(self):
        self.configure("--tool-ptyxis")
        self.home.ok("uninstall")
        self.assertEqual(self.palettes(), ["Catppuccin Mocha", "Linux"])
        self.assertFalse(os.path.exists(self.palette))

    def test_a_ptyxis_with_no_profiles_is_only_given_the_palette(self):
        store = json.loads(self.home.read(self.home._files["gsettings.json"]))
        del store[self.SCHEMA]
        self.home.write_settings(store)
        self.configure("--tool-ptyxis")
        self.assertTrue(os.path.exists(self.palette))


class BatTest(unittest.TestCase):
    def setUp(self):
        self.home = FakeHome(commands=COMMANDS)
        self.addCleanup(self.home.close)
        self.theme = f"{self.home.config}/bat/themes/gattuccino.tmTheme"
        self.environment = f"{self.home.config}/environment.d/60-gattuccino-bat.conf"
        for name in ("BAT_THEME", "BAT_CONFIG_PATH"):
            self.home.env.pop(name, None)

    def configure(self, *args):
        return self.home.ok("configure", "--no-shell-theme", "--no-gtk-theme", *args)

    def builds(self):
        return self.home.log().count("bat cache --build")

    def test_the_theme_is_the_official_one_of_the_flavor_under_two_lines_that_say_whose_file_it_is(self):
        # the light style is Latte
        self.configure("--tool-bat")
        text = self.home.read(self.theme)
        lines = text.splitlines()
        self.assertTrue(lines[0].startswith("<?xml"))
        self.assertEqual(lines[1], "<!-- gattuccino: bat theme (flavor=latte, accent=teal) -->")
        official = read(bat.theme_file("latte"))
        self.assertTrue(text.endswith(official.partition("\n")[2]))        # all the rest, unchanged
        with open(self.theme, "rb") as f:                                   # and bat can read it
            data = plistlib.load(f)
        self.assertEqual(data["name"], "Catppuccin Latte")
        self.assertEqual(len(data["settings"]), 187)

    def test_bat_is_told_to_use_it_by_the_environment_and_its_cache_is_built_once_per_change(self):
        self.configure("--tool-bat")
        self.assertIn("\nBAT_THEME=gattuccino\n", self.home.read(self.environment))
        self.assertEqual(self.builds(), 1)
        self.home.ok("sync")                                                # nothing changed: nothing to build
        self.assertEqual(self.builds(), 1)

        self.home.set_setting(INTERFACE, "color-scheme", "prefer-dark")     # Latte for the light style, Mocha for dark
        self.home.ok("sync")
        self.assertIn("flavor=mocha", self.home.read(self.theme))
        self.assertEqual(self.builds(), 2)

    def test_the_configuration_of_a_person_is_not_touched(self):
        repository = f"{self.home.home}/dotfiles"
        os.makedirs(repository)
        with open(f"{repository}/config", "w") as f:
            f.write('--theme="Catppuccin Mocha"')
        os.makedirs(f"{self.home.config}/bat")
        os.symlink(f"{repository}/config", f"{self.home.config}/bat/config")
        self.configure("--tool-bat")
        self.configure("--no-tool-bat")
        self.assertEqual(self.home.read(f"{repository}/config"), '--theme="Catppuccin Mocha"')
        self.assertTrue(os.path.islink(f"{self.home.config}/bat/config"))

    def test_turning_it_off_takes_the_theme_and_the_variable_away_and_builds_the_cache_again(self):
        self.configure("--tool-bat")
        self.configure("--no-tool-bat")
        self.assertFalse(os.path.exists(self.theme))
        self.assertFalse(os.path.exists(self.environment))
        self.assertEqual(self.builds(), 2)

    def test_shells_that_still_have_the_variable_keep_a_theme_to_find_until_the_next_login(self):
        # bat warns about a theme it does not know, and the variable stays in a shell until it is started again
        self.configure("--tool-bat")
        self.home.env["BAT_THEME"] = "gattuccino"                           # a shell of the session, after the login
        self.configure("--no-tool-bat")
        self.assertTrue(os.path.exists(self.theme))
        self.assertFalse(os.path.exists(self.environment))                  # but the next login will not have it

        del self.home.env["BAT_THEME"]                                      # the next login
        self.home.ok("sync")
        self.assertFalse(os.path.exists(self.theme))

    def test_it_says_to_log_in_again_and_when_a_variable_of_the_shell_wins(self):
        self.assertIn("log out and back in", self.configure("--tool-bat"))
        self.home.env["BAT_THEME"] = "gattuccino"
        self.assertNotIn("BAT_THEME is", self.configure("--tool-bat"))
        self.home.env["BAT_THEME"] = "Nord"
        self.assertIn("BAT_THEME is 'Nord' in your shell, and wins", self.configure("--tool-bat"))

    def test_uninstall_takes_everything_away(self):
        self.configure("--tool-bat")
        self.home.ok("uninstall")
        self.assertFalse(os.path.exists(self.theme))
        self.assertFalse(os.path.exists(self.environment))


class GnomeTextEditorTest(unittest.TestCase):
    SCHEMA = "org.gnome.TextEditor"

    def setUp(self):
        self.home = FakeHome(commands=COMMANDS)
        self.addCleanup(self.home.close)
        store = json.loads(self.home.read(self.home._files["gsettings.json"]))
        store[self.SCHEMA] = {"style-scheme": "Adwaita", "style-variant": "follow"}
        self.home.write_settings(store)
        folder = f"{self.home.data}/gtksourceview-5/styles"
        self.light, self.dark = f"{folder}/gattuccino.xml", f"{folder}/gattuccino-dark.xml"

    def configure(self, *args):
        return self.home.ok("configure", "--no-shell-theme", "--no-gtk-theme", *args)

    def scheme(self):
        return self.home.settings(self.SCHEMA, "style-scheme")

    def test_there_are_two_schemes_that_name_each_other_as_their_variant(self):
        self.configure("--tool-gnome-text-editor", "--flavor", "macchiato")
        light, dark = ElementTree.parse(self.light).getroot(), ElementTree.parse(self.dark).getroot()
        self.assertEqual((light.get("id"), light.get("name")), ("gattuccino", "Gattuccino"))
        self.assertEqual((dark.get("id"), dark.get("name")), ("gattuccino-dark", "Gattuccino Dark"))
        props = lambda root: {p.get("name"): p.text for p in root.find("metadata")}  # noqa: E731
        self.assertEqual(props(light), {"variant": "light", "dark-variant": "gattuccino-dark"})
        self.assertEqual(props(dark), {"variant": "dark", "light-variant": "gattuccino"})
        # Latte for the light one and the dark flavor chosen for the dark one
        color = lambda root, name: next(c.get("value") for c in root.findall("color") if c.get("name") == name)  # noqa: E731
        self.assertEqual(color(light, "base"), palette.color("latte", "base").lower())
        self.assertEqual(color(dark, "base"), palette.color("macchiato", "base").lower())
        self.assertTrue(self.home.read(self.light).splitlines()[1].startswith("<!-- gattuccino: gnome-text-editor scheme"))

    def test_the_accent_is_the_cursor_and_the_current_line_number_and_all_the_rest_is_the_official_port(self):
        theme = read(gnome_text_editor.theme_file("mocha"))
        changed = gnome_text_editor.scheme_text("mocha", "teal", dark=True)
        self.assertIn('<style name="cursor"                      foreground="teal"/>', changed)
        self.assertRegex(changed, r'<style name="current-line-number"\s+background="surface0" foreground="teal"')
        # the lines of the official file that are not here: its own id, and the two accent lines
        official = set(theme.splitlines())
        ours = set(changed.splitlines())
        gone = official - ours
        self.assertEqual(len(gone), 3, gone)                               # the scheme line, the cursor, the line number
        self.assertTrue(any("style-scheme id=" in line for line in gone))
        self.assertTrue(any('name="cursor"' in line for line in gone))
        self.assertTrue(any('name="current-line-number"' in line for line in gone))

    @unittest.skipUnless(shutil.which("xmllint") and os.path.exists("/usr/share/gtksourceview-5/styles/styles.rng"),
                         "no xmllint, or no schema of GtkSourceView")
    def test_the_schemes_are_valid_for_gtksourceview(self):
        # its schema does not know the metadata that its own schemes use for their variants: all the rest is checked
        for flavor, dark in (("latte", False), ("mocha", True)):
            text = re.sub(r"\s*<metadata>.*?</metadata>", "", gnome_text_editor.scheme_text(flavor, "teal", dark))
            with tempfile.NamedTemporaryFile("w", suffix=".xml", delete=False) as f:
                f.write(text)
            self.addCleanup(os.remove, f.name)
            result = subprocess.run(["xmllint", "--noout", "--relaxng", "/usr/share/gtksourceview-5/styles/styles.rng",
                                     f.name], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_the_editor_is_pointed_at_the_light_one_and_gets_back_what_it_had(self):
        self.configure("--tool-gnome-text-editor")
        self.assertEqual(self.scheme(), "gattuccino")
        self.home.ok("sync")                                                # again: what it had is not lost
        self.configure("--no-tool-gnome-text-editor")
        self.assertEqual(self.scheme(), "Adwaita")
        for path in (self.light, self.dark):
            self.assertFalse(os.path.exists(path), path)

    def test_a_scheme_chosen_by_hand_since_is_left_alone_when_it_is_turned_off(self):
        self.configure("--tool-gnome-text-editor")
        self.home.set_setting(self.SCHEMA, "style-scheme", "Builder")
        self.configure("--no-tool-gnome-text-editor")
        self.assertEqual(self.scheme(), "Builder")

    def test_it_follows_the_accent(self):
        self.configure("--tool-gnome-text-editor")
        self.home.set_setting(INTERFACE, "accent-color", "pink")
        self.home.ok("sync")
        self.assertIn('foreground="pink"/>', self.home.read(self.dark))
        self.assertIn('name="cursor"                      foreground="pink"', self.home.read(self.light))

    def test_it_says_when_the_editor_is_kept_in_one_style(self):
        self.home.set_setting(self.SCHEMA, "style-variant", "dark")
        out = self.configure("--tool-gnome-text-editor")
        self.assertIn("GNOME Text Editor is set to stay dark", out)
        self.home.set_setting(self.SCHEMA, "style-variant", "follow")
        self.assertNotIn("is set to stay", self.configure("--tool-gnome-text-editor"))

    def test_uninstall_puts_everything_back(self):
        self.configure("--tool-gnome-text-editor")
        self.home.ok("uninstall")
        self.assertEqual(self.scheme(), "Adwaita")
        for path in (self.light, self.dark):
            self.assertFalse(os.path.exists(path), path)


class ClaudeCodeTest(unittest.TestCase):
    def setUp(self):
        self.home = FakeHome(commands=COMMANDS)
        self.addCleanup(self.home.close)
        self.folder = f"{self.home.home}/.claude"
        self.theme = f"{self.folder}/themes/gattuccino.json"
        self.settings = f"{self.folder}/settings.json"

    def configure(self, *args):
        return self.home.ok("configure", "--no-shell-theme", "--no-gtk-theme", *args)

    def put_settings(self, text):
        os.makedirs(self.folder, exist_ok=True)
        with open(self.settings, "w") as f:
            f.write(text)

    def theme_json(self):
        return json.loads(self.home.read(self.theme))

    def test_every_color_has_a_name_claude_code_knows_and_is_a_color_it_takes(self):
        colors = claude_code.overrides("mocha", "teal")
        self.assertEqual(len(colors), 72)   # all the tokens of its themes
        for name, value in colors.items():
            self.assertRegex(value, r"^#[0-9a-f]{6}$", name)

    def test_the_accent_is_the_brand_and_the_flavor_is_the_rest(self):
        mocha = claude_code.overrides("mocha", "teal")
        self.assertEqual(mocha["claude"], palette.color("mocha", "teal").lower())
        self.assertEqual(mocha["text"], palette.color("mocha", "text").lower())
        self.assertEqual(mocha["error"], palette.color("mocha", "red").lower())
        self.assertNotEqual(claude_code.overrides("mocha", "pink")["claude"], mocha["claude"])
        self.assertEqual(json.loads(claude_code.theme_text("latte", "teal"))["base"], "light")
        self.assertEqual(json.loads(claude_code.theme_text("frappe", "teal"))["base"], "dark")

    def test_it_writes_the_theme_and_chooses_it_and_puts_back_what_was_chosen(self):
        self.put_settings('{\n  "model": "sonnet",\n  "theme": "custom:catppuccin-mocha"\n}\n')
        self.configure("--tool-claude-code")
        theme = self.theme_json()
        self.assertEqual((theme["name"], theme["base"]), ("Gattuccino", "light"))   # the light style is Latte
        self.assertTrue(self.home.read(self.theme).splitlines()[1].lstrip().startswith('"gattuccino":'))
        self.assertTrue(is_ours(self.theme))
        self.assertEqual(json.loads(self.home.read(self.settings)),
                         {"model": "sonnet", "theme": "custom:gattuccino"})

        self.configure("--no-tool-claude-code")
        self.assertFalse(os.path.exists(self.theme))
        self.assertEqual(json.loads(self.home.read(self.settings)),
                         {"model": "sonnet", "theme": "custom:catppuccin-mocha"})

    def test_a_settings_file_with_no_theme_gets_none_back_and_one_that_is_not_there_is_not_left_behind(self):
        self.configure("--tool-claude-code")
        self.assertEqual(json.loads(self.home.read(self.settings)), {"theme": "custom:gattuccino"})
        self.configure("--no-tool-claude-code")
        self.assertEqual(json.loads(self.home.read(self.settings)), {})

    def test_a_theme_that_was_chosen_since_is_left_as_it_is(self):
        self.configure("--tool-claude-code")
        self.put_settings('{"theme": "dark"}\n')
        self.configure("--no-tool-claude-code")
        self.assertEqual(json.loads(self.home.read(self.settings)), {"theme": "dark"})

    def test_a_symlinked_or_unreadable_settings_file_is_not_written(self):
        os.makedirs(self.folder)
        target = f"{self.home.home}/dotfiles-settings.json"
        with open(target, "w") as f:
            f.write('{"theme": "dark"}\n')
        os.symlink(target, self.settings)
        out = self.configure("--tool-claude-code")
        self.assertIn("is a symlink", out)
        self.assertEqual(self.home.read(target), '{"theme": "dark"}\n')
        self.assertTrue(os.path.islink(self.settings))
        os.remove(self.settings)
        self.put_settings("{ not json")
        self.assertIn("is not a JSON object", self.configure("--tool-claude-code"))
        self.assertEqual(self.home.read(self.settings), "{ not json")

    def test_a_theme_of_the_persons_own_with_the_name_is_kept_beside_it(self):
        os.makedirs(os.path.dirname(self.theme))
        with open(self.theme, "w") as f:
            f.write('{"name": "Mine", "base": "dark"}\n')
        out = self.configure("--tool-claude-code")
        self.assertIn("kept as gattuccino.json.before-gattuccino", out)
        self.configure("--no-tool-claude-code")
        self.assertEqual(self.home.read(self.theme), '{"name": "Mine", "base": "dark"}\n')


class StarshipTest(unittest.TestCase):
    CONFIG = ('"$schema" = \'https://starship.rs/config-schema.json\'\n\nformat = """\n[$directory](fg:mauve)\\\n$character"""\n\n'
              "palette = 'catppuccin_mocha'\n\n[directory]\nstyle = \"fg:accent\"\n\n[palettes.catppuccin_mocha]\nbase = \"#1e1e2e\"\n")

    def setUp(self):
        self.home = FakeHome(commands=COMMANDS)
        self.addCleanup(self.home.close)
        self.original = f"{self.home.home}/dotfiles/starship.toml"
        os.makedirs(os.path.dirname(self.original))
        with open(self.original, "w") as f:
            f.write(self.CONFIG)
        self.path = f"{self.home.config}/starship.toml"
        self.backup = self.path + ".before-gattuccino"
        os.makedirs(self.home.config, exist_ok=True)
        os.symlink(self.original, self.path)

    def configure(self, *args):
        return self.home.ok("configure", "--no-shell-theme", "--no-gtk-theme", *args)

    def test_the_file_starship_reads_is_written_with_the_palette_and_the_link_is_moved_aside_not_written_through(self):
        self.configure("--tool-starship")
        text = self.home.read(self.path)
        self.assertTrue(text.startswith("# gattuccino: starship configuration (flavor=latte, accent=teal)\n"))
        table = text[text.index("[palettes.gattuccino]"):]
        self.assertIn(f'base = "{palette.color("latte", "base").lower()}"', table)
        self.assertIn(f'accent = "{palette.color("latte", "teal").lower()}"', table)
        self.assertEqual(self.home.read(self.original), self.CONFIG)   # untouched
        self.assertFalse(os.path.islink(self.path))
        self.assertEqual(os.readlink(self.backup), self.original)      # the link, as it was

    def test_turning_it_off_puts_the_link_back(self):
        self.configure("--tool-starship")
        self.configure("--no-tool-starship")
        self.assertEqual(os.readlink(self.path), self.original)
        self.assertFalse(os.path.lexists(self.backup))
        self.assertEqual(self.home.read(self.original), self.CONFIG)

    def test_the_palette_line_is_the_one_at_the_top_and_the_rest_of_the_file_is_the_persons_own(self):
        self.configure("--tool-starship")
        text = self.home.read(self.path)
        self.assertEqual(text.count("palette = "), 1)
        self.assertIn("palette = 'gattuccino'\n", text)
        self.assertNotIn("palette = 'catppuccin_mocha'", text)
        self.assertIn('format = """\n[$directory](fg:mauve)\\\n$character"""', text)   # a line of a string that starts with [
        self.assertIn('[directory]\nstyle = "fg:accent"', text)
        self.assertIn("[palettes.catppuccin_mocha]", text)

    def test_a_config_with_no_palette_line_gets_one_before_the_first_table(self):
        text = starship.make('format = "$character"\n\n[character]\nsymbol = ">"\n', "mocha", "pink", "x")
        self.assertLess(text.index("palette = 'gattuccino'"), text.index("[character]"))
        self.assertIn(f'accent = "{palette.color("mocha", "pink").lower()}"', text)

    def test_a_table_of_the_name_that_was_in_the_file_is_replaced_not_doubled(self):
        text = starship.make('[palettes.gattuccino]\nbase = "#000000"\n', "mocha", "pink", "x")
        self.assertEqual(text.count("[palettes.gattuccino]"), 1)
        self.assertNotIn("#000000", text)

    def test_it_follows_the_style_and_remembers_where_the_configuration_is(self):
        self.configure("--tool-starship", "--flavor", "frappe")
        self.assertIn('base = "#eff1f5"', self.home.read(self.path))              # the light style is Latte
        self.home.set_setting(INTERFACE, "color-scheme", "prefer-dark")
        self.configure("--tool-starship", "--flavor", "frappe")                   # the link is not there any more
        text = self.home.read(self.path)
        self.assertIn('base = "#303446"', text.split("[palettes.gattuccino]")[1])
        self.assertIn("(flavor=frappe,", text)

    def test_the_path_that_starship_config_names_is_the_one_written_and_is_remembered(self):
        named = f"{self.home.home}/zdot/starship.toml"
        os.makedirs(os.path.dirname(named))
        os.symlink(self.original, named)
        self.home.env["STARSHIP_CONFIG"] = named
        self.configure("--tool-starship")
        self.assertTrue(is_ours(named))
        del self.home.env["STARSHIP_CONFIG"]                                       # the extension has no shell
        self.home.set_setting(INTERFACE, "color-scheme", "prefer-dark")
        self.configure("--tool-starship")
        self.assertIn("(flavor=mocha,", self.home.read(named))
        self.assertTrue(os.path.islink(self.path))                                 # the other one not touched

    def test_a_file_of_the_persons_own_is_kept_beside_it_and_put_back(self):
        os.remove(self.path)
        with open(self.path, "w") as f:
            f.write(self.CONFIG)
        out = self.configure("--tool-starship")
        self.assertIn("kept as starship.toml.before-gattuccino", out)
        self.assertEqual(self.home.read(self.backup), self.CONFIG)
        self.configure("--tool-starship", "--flavor", "frappe")                   # made of the one kept
        self.assertIn("palette = 'gattuccino'", self.home.read(self.path))
        self.configure("--no-tool-starship")
        self.assertEqual(self.home.read(self.path), self.CONFIG)

    def test_with_no_configuration_there_is_a_note_and_no_file(self):
        os.remove(self.path)
        out = self.configure("--tool-starship")
        self.assertIn("no configuration to make the theme of", out)
        self.assertFalse(os.path.exists(self.path))


class LazygitTest(unittest.TestCase):
    def setUp(self):
        self.home = FakeHome(commands=COMMANDS)
        self.addCleanup(self.home.close)
        self.folder = f"{self.home.config}/lazygit"
        self.theme, self.config = f"{self.folder}/gattuccino.yml", f"{self.folder}/config.yml"
        self.environment = f"{self.home.config}/environment.d/60-gattuccino-lazygit.conf"
        self.home.env.pop("LG_CONFIG_FILE", None)

    def configure(self, *args):
        return self.home.ok("configure", "--no-shell-theme", "--no-gtk-theme", *args)

    def test_the_theme_is_the_official_one_of_the_flavor_and_accent_and_the_variable_lists_it_after_the_config(self):
        os.makedirs(self.folder)
        with open(self.config, "w") as f:
            f.write("gui:\n  nerdFontsVersion: '3'\n")
        self.configure("--tool-lazygit")                                   # Latte, teal
        text = self.home.read(self.theme)
        self.assertTrue(text.startswith("# gattuccino: lazygit theme (flavor=latte, accent=teal)\n"))
        self.assertTrue(text.endswith(read(lazygit.theme_file("latte", "teal"))))
        self.assertEqual(self.home.read(self.config), "gui:\n  nerdFontsVersion: '3'\n")   # not touched
        self.assertIn(f"\nLG_CONFIG_FILE={self.config},{self.theme}\n", self.home.read(self.environment))

    def test_a_config_that_is_not_there_is_made_empty_because_lazygit_stops_for_a_file_it_is_told_of(self):
        out = self.configure("--tool-lazygit")
        self.assertEqual(self.home.read(self.config), "")
        self.assertIn("was not there", out)

    def test_it_follows_the_style_and_the_accent(self):
        self.configure("--tool-lazygit", "--flavor", "macchiato")
        self.home.set_setting(INTERFACE, "color-scheme", "prefer-dark")
        self.home.set_setting(INTERFACE, "accent-color", "pink")
        self.home.ok("sync")
        self.assertTrue(self.home.read(self.theme).endswith(read(lazygit.theme_file("macchiato", "pink"))))

    def test_it_says_to_log_in_again_until_the_variable_is_there_and_when_the_shell_has_another(self):
        self.assertIn("log out and back in", self.configure("--tool-lazygit"))
        self.home.env["LG_CONFIG_FILE"] = f"{self.config},{self.theme}"
        self.assertNotIn("log out and back in", self.configure("--tool-lazygit"))
        self.home.env["LG_CONFIG_FILE"] = "/mine.yml"
        self.assertIn("'/mine.yml' in your shell", self.configure("--tool-lazygit"))

    def test_a_shell_that_still_has_the_variable_does_not_find_a_file_missing_until_the_next_login(self):
        self.configure("--tool-lazygit")
        self.home.env["LG_CONFIG_FILE"] = f"{self.config},{self.theme}"
        self.configure("--no-tool-lazygit")
        self.assertTrue(os.path.exists(self.theme))                        # kept, with nothing in it
        self.assertNotIn("activeBorderColor", self.home.read(self.theme))
        self.assertFalse(os.path.exists(self.environment))
        del self.home.env["LG_CONFIG_FILE"]                                # the next login
        self.home.ok("sync")
        self.assertFalse(os.path.exists(self.theme))

    def test_turning_it_off_takes_the_files_away(self):
        self.configure("--tool-lazygit")
        self.configure("--no-tool-lazygit")
        self.assertFalse(os.path.exists(self.theme))
        self.assertFalse(os.path.exists(self.environment))


class LazyVimTest(unittest.TestCase):
    def setUp(self):
        self.home = FakeHome(commands=COMMANDS)
        self.addCleanup(self.home.close)
        self.folder = f"{self.home.config}/nvim"
        self.path = f"{self.folder}/lua/plugins/gattuccino.lua"
        os.makedirs(f"{self.folder}/lua/plugins")
        with open(f"{self.folder}/lazyvim.json", "w") as f:
            f.write("{}\n")

    def configure(self, *args):
        return self.home.ok("configure", "--no-shell-theme", "--no-gtk-theme", *args)

    def test_it_is_lazyvim_when_there_is_the_file_of_lazyvim(self):
        desktop = Desktop(environment=self.home.env)
        self.assertTrue(lazyvim.LazyVim().installed(desktop))
        os.remove(f"{self.folder}/lazyvim.json")
        self.assertFalse(lazyvim.LazyVim().installed(desktop))

    def test_the_file_has_the_plugin_with_the_flavors_the_accent_and_the_colorscheme_of_the_plugin(self):
        self.configure("--tool-lazyvim", "--flavor", "macchiato")
        text = self.home.read(self.path)
        self.assertTrue(text.startswith("-- gattuccino: lazyvim theme (flavor=latte and macchiato, accent=teal)\n"))
        self.assertTrue(is_ours(self.path))
        self.assertIn('background = { light = "latte", dark = "macchiato" }', text)
        self.assertIn('flavour = "auto"', text)                          # the background of Neovim decides
        self.assertIn("local accent = colors.teal", text)
        for group in ("Cursor", "lCursor", "CursorIM", "TermCursor"):
            self.assertIn(f"{group} = {{ fg = colors.base, bg = accent }}", text)
        self.assertIn("CursorLineNr = { fg = accent }", text)
        # not "catppuccin", which is a colorscheme of Neovim's own (Latte and Mocha only)
        self.assertIn('pcall(vim.cmd.colorscheme, "catppuccin-nvim")', text)

    def test_every_accent_is_a_color_of_the_plugin(self):
        for accent in palette.ACCENTS:
            self.assertIn(f"colors.{accent}\n", lazyvim.spec_text("mocha", accent))
            self.assertIn(accent, palette.FLAVORS["mocha"])

    def test_it_follows_the_accent_and_the_dark_flavor(self):
        self.configure("--tool-lazyvim", "--flavor", "frappe")
        self.home.set_setting(INTERFACE, "accent-color", "pink")
        self.home.ok("sync")
        text = self.home.read(self.path)
        self.assertIn('dark = "frappe"', text)
        self.assertIn("local accent = colors.pink", text)

    def test_turning_it_off_takes_the_file_away_and_a_file_of_the_persons_own_is_put_back(self):
        self.configure("--tool-lazyvim")
        self.configure("--no-tool-lazyvim")
        self.assertFalse(os.path.exists(self.path))
        with open(self.path, "w") as f:
            f.write("return {}\n")
        out = self.configure("--tool-lazyvim")
        self.assertIn("kept as gattuccino.lua.before-gattuccino", out)
        self.configure("--no-tool-lazyvim")
        self.assertEqual(self.home.read(self.path), "return {}\n")

    def test_a_configuration_in_a_symlink_is_not_written_through_and_the_note_has_the_file(self):
        dotfiles = f"{self.home.home}/dotfiles/nvim"
        os.makedirs(f"{dotfiles}/lua/plugins")
        shutil.copy(f"{self.folder}/lazyvim.json", dotfiles)
        shutil.rmtree(self.folder)
        os.symlink(dotfiles, self.folder)
        out = self.configure("--tool-lazyvim")
        self.assertEqual(os.listdir(f"{dotfiles}/lua/plugins"), [])
        self.assertIn("is not written", out)
        self.assertIn('"catppuccin/nvim"', out)                                # the content, to put there
        self.configure("--no-tool-lazyvim")
        self.assertEqual(os.listdir(f"{dotfiles}/lua/plugins"), [])


class PapirusTest(unittest.TestCase):
    COLORS = ("cat-latte-teal", "cat-latte-pink", "cat-macchiato-pink", "cat-mocha-teal", "cat-mocha-blue")

    def setUp(self):
        self.home = FakeHome(commands=COMMANDS)
        self.addCleanup(self.home.close)
        self.system = f"{self.home.root}/usr/share/icons"
        self.overlay = f"{self.home.data}/icons"
        os.makedirs(f"{self.system}/Papirus")
        for size in papirus.SIZES:
            places = f"{self.system}/Papirus/{size}/places"
            os.makedirs(places)
            os.symlink(size, f"{self.system}/Papirus/{size}@2x")
            for color in self.COLORS:
                for name in (f"folder-{color}.svg", f"folder-{color}-documents.svg", f"user-{color}-home.svg",
                             f"folder-{color}-image-people.svg"):
                    with open(f"{places}/{name}", "w") as f:
                        f.write(f"<svg>{name}</svg>")
            os.symlink("folder-cat-mocha-blue.svg", f"{places}/folder.svg")   # what papirus-folders left
            os.symlink("folder-cat-mocha-blue-image-people.svg", f"{places}/folder-image-people.svg")
            # what the theme itself makes of them: a folder with no icon of its own (a hidden one, say) and Public
            os.symlink("folder.svg", f"{places}/inode-directory.svg")
            os.symlink("folder-image-people.svg", f"{places}/folder-publicshare.svg")
            os.makedirs(f"{self.system}/Papirus/{size}/mimetypes")
            os.symlink("../places/folder.svg", f"{self.system}/Papirus/{size}/mimetypes/inode-directory.svg")
            with open(f"{places}/unrelated.svg", "w") as f:                    # not a folder: not touched
                f.write("<svg/>")
        self.index("Papirus")
        # Papirus-Dark has its own folder for the small sizes, and links the others to Papirus
        os.makedirs(f"{self.system}/Papirus-Dark")
        self.index("Papirus-Dark")
        for size in papirus.SIZES:
            os.symlink(f"../Papirus/{size}", f"{self.system}/Papirus-Dark/{size}")
        self.home.set_setting(INTERFACE, "icon-theme", "Papirus")

    def index(self, theme):
        with open(f"{self.system}/{theme}/index.theme", "w") as f:
            f.write(f"[Icon Theme]\nName={theme}\n")

    def configure(self, *args):
        return self.home.ok("configure", "--no-shell-theme", "--no-gtk-theme", *args)

    def target(self, theme, size, name):
        return os.readlink(f"{self.overlay}/{theme}/{size}/places/{name}")

    def test_it_needs_the_catppuccin_folders_in_papirus(self):
        desktop = Desktop(environment=self.home.env)
        self.assertTrue(papirus.Papirus().installed(desktop))
        for size in papirus.SIZES:
            for name in os.listdir(f"{self.system}/Papirus/{size}/places"):
                if name.endswith("-documents.svg"):
                    os.remove(f"{self.system}/Papirus/{size}/places/{name}")
        self.assertFalse(papirus.Papirus().installed(desktop))
        self.assertIn("Papirus with the Catppuccin folders is not installed", self.configure("--tool-papirus"))
        self.assertFalse(os.path.exists(f"{self.overlay}/Papirus"))

    def test_the_overlay_links_the_folders_of_the_flavor_and_accent_in_use_and_the_system_is_not_touched(self):
        before = os.readlink(f"{self.system}/Papirus/48x48/places/folder.svg")
        self.configure("--tool-papirus")                                    # Latte, teal
        folder = f"{self.system}/Papirus/48x48/places"
        self.assertEqual(self.target("Papirus", "48x48", "folder.svg"), f"{folder}/folder-cat-latte-teal.svg")
        self.assertEqual(self.target("Papirus", "48x48", "folder-documents.svg"), f"{folder}/folder-cat-latte-teal-documents.svg")
        self.assertEqual(self.target("Papirus", "22x22", "user-home.svg"), f"{self.system}/Papirus/22x22/places/user-cat-latte-teal-home.svg")
        self.assertEqual(os.readlink(f"{self.system}/Papirus/48x48/places/folder.svg"), before)
        self.assertTrue(os.path.islink(f"{self.overlay}/Papirus/48x48@2x"))    # the size at 2x is a link, as in the system
        self.assertTrue(is_ours(f"{self.overlay}/Papirus/.gattuccino"))

    def test_a_folder_that_has_no_icon_of_its_own_and_public_follow_too(self):
        # Nautilus asks for inode-directory for a hidden folder or one such as repos, and folder-publicshare
        # for Public, which the theme links to folder and to folder-image-people
        self.configure("--tool-papirus")
        for size in papirus.SIZES:
            places = f"{self.overlay}/Papirus/{size}/places"
            self.assertEqual(os.readlink(f"{places}/inode-directory.svg"), "folder.svg")   # as in the system
            self.assertTrue(os.path.realpath(f"{places}/inode-directory.svg").endswith("folder-cat-latte-teal.svg"))
            self.assertTrue(os.path.realpath(f"{places}/folder-publicshare.svg").endswith("folder-cat-latte-teal-image-people.svg"))
            mimetype = f"{self.overlay}/Papirus/{size}/mimetypes/inode-directory.svg"
            self.assertTrue(os.path.realpath(mimetype).endswith("folder-cat-latte-teal.svg"))

    def test_papirus_dark_follows_through_the_links_of_the_system(self):
        self.configure("--tool-papirus")
        self.assertEqual(self.target("Papirus-Dark", "48x48", "folder.svg"),
                         f"{self.system}/Papirus/48x48/places/folder-cat-latte-teal.svg")
        self.assertFalse(os.path.exists(f"{self.overlay}/Papirus-Light"))      # not there: not made

    def test_it_follows_the_style_and_the_accent(self):
        self.configure("--tool-papirus", "--flavor", "macchiato")
        self.home.set_setting(INTERFACE, "color-scheme", "prefer-dark")
        self.home.set_setting(INTERFACE, "accent-color", "pink")
        self.home.ok("sync")
        self.assertEqual(self.target("Papirus", "32x32", "folder.svg"),
                         f"{self.system}/Papirus/32x32/places/folder-cat-macchiato-pink.svg")
        names = os.listdir(f"{self.overlay}/Papirus/32x32/places")
        self.assertEqual(sorted(names), ["folder-documents.svg", "folder-image-people.svg", "folder-publicshare.svg",
                                         "folder.svg", "inode-directory.svg", "user-home.svg"])   # none of the old color
        self.assertNotIn("unrelated.svg", names)

    def test_a_color_that_is_not_in_papirus_is_said_and_the_folders_are_left_as_they_are(self):
        self.home.set_setting(INTERFACE, "color-scheme", "prefer-dark")
        out = self.configure("--tool-papirus", "--flavor", "frappe")       # the fake Papirus has no frappe
        self.assertIn("cat-frappe-teal is not among", out)
        self.assertFalse(os.path.exists(f"{self.overlay}/Papirus"))

    def test_turning_it_off_takes_the_overlay_away_and_what_is_yours_in_it_stays(self):
        self.configure("--tool-papirus")
        mine = f"{self.overlay}/Papirus/48x48/places/mine.svg"
        with open(mine, "w") as f:
            f.write("<svg/>")
        self.configure("--no-tool-papirus")
        self.assertTrue(os.path.exists(mine))
        self.assertFalse(os.path.lexists(f"{self.overlay}/Papirus/48x48/places/folder.svg"))
        self.assertFalse(os.path.exists(f"{self.overlay}/Papirus/.gattuccino"))
        os.remove(mine)
        self.configure("--tool-papirus")
        self.configure("--no-tool-papirus")
        self.assertFalse(os.path.exists(f"{self.overlay}/Papirus-Dark"))      # all of it gone, nothing left of it

    def test_a_papirus_of_the_persons_own_in_their_folder_is_left_alone_and_said(self):
        os.makedirs(f"{self.overlay}/Papirus-Dark/48x48")
        out = self.configure("--tool-papirus")
        self.assertIn("is yours", out)
        self.assertEqual(os.listdir(f"{self.overlay}/Papirus-Dark/48x48"), [])
        self.assertTrue(os.path.exists(f"{self.overlay}/Papirus/.gattuccino"))   # the other is made all the same

    def sets(self):
        return [line for line in self.home.log().splitlines() if "icon-theme" in line and "set" in line]

    def test_the_applications_that_are_open_are_made_to_load_the_icons_again_once_the_folders_change(self):
        # GTK looks at the folders of a theme only when asked for an icon: another icon theme for a moment does it
        self.configure("--tool-papirus")
        self.assertEqual(self.sets(), ["gsettings set org.gnome.desktop.interface icon-theme 'Papirus-Dark'",
                                       "gsettings set org.gnome.desktop.interface icon-theme 'Papirus'"])
        self.assertEqual(self.home.settings(INTERFACE, "icon-theme"), "Papirus")              # as it was

        self.configure("--tool-papirus")                                                      # nothing changed: no flicker
        self.assertEqual(len(self.sets()), 2)

        self.home.set_setting(INTERFACE, "accent-color", "pink")
        self.home.ok("sync")                                                                  # the accent changed
        self.assertEqual(len(self.sets()), 4)
        self.assertEqual(self.home.settings(INTERFACE, "icon-theme"), "Papirus")

        self.configure("--no-tool-papirus")                                                   # and when it is turned off
        self.assertEqual(len(self.sets()), 6)
        self.assertEqual(self.home.settings(INTERFACE, "icon-theme"), "Papirus")

    def test_the_icon_theme_in_use_is_never_left_changed_and_a_theme_that_is_not_papirus_is_not_touched(self):
        self.home.set_setting(INTERFACE, "icon-theme", "Papirus-Dark")
        self.configure("--tool-papirus")
        self.assertEqual(self.sets()[0], "gsettings set org.gnome.desktop.interface icon-theme 'Papirus'")   # the other one
        self.assertEqual(self.home.settings(INTERFACE, "icon-theme"), "Papirus-Dark")
        count = len(self.sets())
        self.home.set_setting(INTERFACE, "icon-theme", "Adwaita")
        self.home.set_setting(INTERFACE, "accent-color", "pink")
        self.home.ok("sync")
        self.assertEqual(len(self.sets()), count)                                             # not asked to change it
        self.assertEqual(self.home.settings(INTERFACE, "icon-theme"), "Adwaita")

    def test_it_says_when_the_icon_theme_is_not_papirus(self):
        self.home.set_setting(INTERFACE, "icon-theme", "Adwaita")
        self.assertIn("Your icon theme is Adwaita", self.configure("--tool-papirus"))
        self.home.set_setting(INTERFACE, "icon-theme", "Papirus-Dark")
        self.assertNotIn("Your icon theme", self.configure("--tool-papirus"))
