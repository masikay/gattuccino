"""LazyVim, the distribution of Neovim, which loads every file of `lua/plugins` in the
configuration of Neovim (`$XDG_CONFIG_HOME/nvim`, or `~/.config/nvim`) as plugin specs, merged
with its own, and which comes with the plugin of the official Catppuccin port,
https://github.com/catppuccin/nvim, `catppuccin`, as a colorscheme it does not use.

One file is written, `lua/plugins/gattuccino.lua`, with two specs: the plugin `catppuccin` with
options, and `LazyVim` with the option `colorscheme`, which loads `catppuccin-nvim` (the name
the plugin gave its colorscheme when Neovim 0.12 brought one of its own, `catppuccin`, which is
Latte and Mocha only; the old name is the fallback). The plugin is the port itself, with its
own options and nothing of its code changed:

- `flavour = "auto"`, with `background = { light = "latte", dark = DARK }`: Catppuccin follows
  the `background` of Neovim, which Neovim sets from the terminal (Ghostty, Ptyxis and the like
  follow the style of the desktop), so Latte shows in the light style and the dark flavor in the
  dark one with nothing written again, and a Neovim that is open follows as the style changes
  where the terminal says so;
- `custom_highlights`: the accent in use for the cursor and the number of the current line,
  where the port has rosewater and lavender, the same two places as in the other tools.

A new Neovim has a new flavor and accent: the file is written again when they change, and a
Neovim that is running reads it when it is started (or `:Lazy reload catppuccin`).

The configuration of Neovim is often a symlink into a dotfiles repository, and is never written
through: when `nvim`, `lua` or `plugins` is a link, nothing is written, and a note gives the
file to put there.
"""

import os

from .. import palette
from . import Tool, header, remove_managed, same_content, write_managed

def spec_text(flavor_dark: str, accent: str) -> str:
    """The file, as Lua."""
    return f'''return {{
  {{
    "catppuccin/nvim",
    name = "catppuccin",
    opts = {{
      flavour = "auto",
      background = {{ light = "latte", dark = "{flavor_dark}" }},
      custom_highlights = function(colors)
        local accent = colors.{accent}
        return {{
          Cursor = {{ fg = colors.base, bg = accent }},
          lCursor = {{ fg = colors.base, bg = accent }},
          CursorIM = {{ fg = colors.base, bg = accent }},
          TermCursor = {{ fg = colors.base, bg = accent }},
          CursorLineNr = {{ fg = accent }},
        }}
      end,
    }},
  }},
  {{
    "LazyVim/LazyVim",
    opts = {{
      -- Neovim 0.12 has a colorscheme of its own called catppuccin, which the plugin renamed itself
      -- to get away from (catppuccin-nvim): the plugin's is the one wanted
      colorscheme = function()
        if not pcall(vim.cmd.colorscheme, "catppuccin-nvim") then
          vim.cmd.colorscheme("catppuccin")
        end
      end,
    }},
  }},
}}
'''


def file_text(dark_flavor: str, accent: str) -> str:
    """The file with the line that says whose it is, as a comment of Lua."""
    text = header("lazyvim theme", f"latte and {dark_flavor}", accent,
                  "# The colors are the ones of the official port, https://github.com/catppuccin/nvim.\n\n")
    text = "\n".join("--" + line[1:] if line.startswith("#") else line for line in text.split("\n"))
    return text + spec_text(dark_flavor, accent)


def through_a_link(root: str, *parts: str) -> bool:
    """Whether a folder under the root is a link, or one of those on the way to it is."""
    path = root
    for part in parts:
        path = os.path.join(path, part)
        if os.path.islink(path):
            return True
    return False


class LazyVim(Tool):
    name = "lazyvim"
    label = "LazyVim"
    command = "nvim"
    help = ("Theme LazyVim, the distribution of Neovim, with Catppuccin, light and dark; it follows the style, "
            "the flavor and the accent (its cursor and current line number)")

    def folder(self, desktop) -> str:
        return f"{desktop.config_dir}/nvim"

    def installed(self, desktop) -> bool:
        return desktop.has("nvim") and os.path.isfile(f"{self.folder(desktop)}/lazyvim.json")

    def path(self, desktop) -> str:
        return f"{self.folder(desktop)}/lua/plugins/gattuccino.lua"

    def sync(self, context):
        desktop = context.desktop
        path = self.path(desktop)
        text = file_text(context.dark_flavor, context.accent)
        if through_a_link(desktop.config_dir, "nvim", "lua", "plugins"):
            context.notes.append(
                f"The configuration of Neovim is, or is in, a symlink, so {path} is not written: put the "
                f"file lua/plugins/gattuccino.lua in the folder it points to, with this in it:\n{spec_text(context.dark_flavor, context.accent)}")
            return
        if not same_content(path, text):
            write_managed(path, text, context.notes)

    def remove(self, context):
        if not through_a_link(context.desktop.config_dir, "nvim", "lua", "plugins"):
            remove_managed(self.path(context.desktop))
