"""dircolors, which turns a file of colors into `LS_COLORS`: the colors of `ls`, and of
the other tools that read that variable (eza, fd, tree, the completion of zsh).

On Fedora, `/etc/profile.d/colorls.sh` runs `dircolors` on the first of
`~/.dir_colors.$TERM`, `~/.dircolors.$TERM`, `~/.dir_colors` and `~/.dircolors` that is
there, in every interactive shell (zsh too, through `/etc/zshrc`). So `~/.dircolors` is
written, with the colors of the flavor in use: folders in the accent, links in sky,
executables in green, archives in red, pictures in mauve, sound and video in pink,
documents in lavender, leftovers in overlay0. Every new shell has them; a shell that is
open keeps the colors it started with.

There is no official Catppuccin port for it (the colors of vivid's themes are where these
come from). A file of the person's own is moved aside and put back when the tool is turned
off, as is a symlink, which is never written through. One of the files read before it, when
there is one, wins: a note says so.
"""

import os

from .. import palette
from . import Tool, header, is_ours, remove_managed, same_content, write_managed

# The terminals dircolors gives colors to (it gives none to the others)
TERMS = ("COLORTERM ?*", "TERM *color*", "TERM *direct*", "TERM xterm*", "TERM alacritty", "TERM foot*",
         "TERM kitty*", "TERM ghostty", "TERM xterm-ghostty", "TERM wezterm", "TERM tmux*", "TERM screen*",
         "TERM linux", "TERM vt100", "TERM rxvt*", "TERM konsole*", "TERM gnome*")

# Files by kind, and the color of the palette of each kind
EXTENSIONS = {
    "red": ".tar .tgz .gz .bz2 .xz .zst .lz .lzma .lz4 .zip .7z .rar .jar .rpm .deb .apk .cpio .iso .img .z .Z",
    "mauve": ".png .jpg .jpeg .gif .bmp .tif .tiff .webp .avif .heic .svg .ico .xcf .kra .psd .raw",
    "pink": ".mp3 .flac .ogg .opus .wav .m4a .aac .mp4 .mkv .webm .avi .mov .m4v .wmv",
    "lavender": ".pdf .epub .odt .ods .odp .doc .docx .xls .xlsx .ppt .pptx .md .txt .rst .tex",
    "overlay0": "*~ *# .bak .old .orig .swp .tmp .part .log",
}

# Where Fedora looks before ~/.dircolors
EARLIER = (".dir_colors.{term}", ".dircolors.{term}", ".dir_colors")


def fg(flavor: str, name: str, bold: bool = False) -> str:
    hex_ = palette.color(flavor, name).lstrip("#")
    rgb = ";".join(str(int(hex_[i:i + 2], 16)) for i in (0, 2, 4))
    return ("01;" if bold else "") + f"38;2;{rgb}"


def bg(flavor: str, name: str) -> str:
    return fg(flavor, name).replace("38;2;", "48;2;", 1)


def colors_text(flavor: str, accent: str) -> str:
    c = lambda name, bold=False: fg(flavor, name, bold)  # noqa: E731
    on = lambda name: f"{fg(flavor, 'base')};{bg(flavor, name)}"  # noqa: E731
    kinds = [
        ("RESET", "0"), ("DIR", c(accent, True)), ("LINK", c("sky")), ("MULTIHARDLINK", "00"),
        ("FIFO", c("yellow")), ("SOCK", c("pink")), ("DOOR", c("pink")),
        ("BLK", c("peach", True)), ("CHR", c("peach", True)),
        ("ORPHAN", f"01;{c('red')};{bg(flavor, 'surface0')}"), ("MISSING", c("red")),
        ("SETUID", on("red")), ("SETGID", on("yellow")), ("CAPABILITY", on("peach")),
        ("STICKY_OTHER_WRITABLE", on("green")), ("OTHER_WRITABLE", f"{c(accent, True)};{bg(flavor, 'surface1')}"),
        ("STICKY", on(accent)), ("EXEC", c("green", True)),
    ]
    lines = list(TERMS) + [""] + [f"{kind} {value}" for kind, value in kinds] + [""]
    for color, names in EXTENSIONS.items():
        lines += [f"{name} {c(color)}" for name in names.split()]
    return (header("dircolors", flavor, accent,
                   "# The colors of `ls` and of the tools that read LS_COLORS, read by every new shell.\n\n")
            + "\n".join(lines) + "\n")


class Dircolors(Tool):
    name = "dircolors"
    label = "dircolors"
    command = "dircolors"
    help = ("Write ~/.dircolors with Catppuccin, the colors of ls and of the tools that read LS_COLORS "
            "(eza, fd, tree); folders are in the accent, and every new shell follows the flavor and the accent")

    def path(self, desktop) -> str:
        return f"{desktop.home}/.dircolors"

    def sync(self, context):
        desktop = context.desktop
        path = self.path(desktop)
        text = colors_text(context.flavor, context.accent)
        if not same_content(path, text):
            write_managed(path, text, context.notes)
        term = desktop.environment.get("TERM", "xterm-256color")
        for name in EARLIER:
            earlier = f"{desktop.home}/{name.format(term=term)}"
            if os.path.lexists(earlier) and not is_ours(earlier):
                context.notes.append(f"{earlier} is read before {path}, so its colors are the ones `ls` shows: "
                                     "move it away for the Catppuccin ones.")
                break

    def remove(self, context):
        remove_managed(self.path(context.desktop))
