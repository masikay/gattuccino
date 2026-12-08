# Gattuccino

The [Catppuccin](https://catppuccin.com) palette for the GNOME desktop: a GNOME Shell theme, matching colors for applications, and three small extensions, all set up by one script.

- **GNOME Shell theme** in Latte for the light style, and in the dark flavor of your choice for the dark style: Frappé, Macchiato or Mocha.
- **Application colors** for GTK 4 / libadwaita and GTK 3, optionally for Flatpak applications too.
- **The style and the accent follow Settings.** Pick *Default* or *Dark* in *Settings > Appearance* and the Shell and applications switch between Latte and your dark flavor; pick an accent there and they use its Catppuccin counterpart.
- **Optional effects:** translucent top bar and popups with the desktop blurred behind them, a floating, rounded top bar that docks when a window comes close, and the accent color on whatever is selected or under the pointer.

This is an unofficial project, named *Gattuccino*: `gatto`, Italian for cat, and `cappuccino` — the same construction as "Catppuccin" itself (cat + cappuccino), carried over into Italian. It is not affiliated with Catppuccin or GNOME.

Until October 2026 this project was itself called `gnome-catppuccin`. An install made under that name is migrated automatically: `apply` moves the preferences and state over, and replaces the old theme folders, application color files and extensions with their new-named equivalents.

## Requirements

- GNOME Shell 48 or later
- Python 3.9 or later, and `git`
- A Sass compiler: `sassc` (packaged by every distribution), or the Python module (`pip install libsass`)
- The [User Themes](https://extensions.gnome.org/extension/19/user-themes/) extension, to load the Shell theme (package `gnome-shell-extension-user-theme` or `gnome-shell-extensions`, depending on the distribution)
- An internet connection the first time, and after each GNOME upgrade, to download the GNOME Shell stylesheets the theme is built from

Optional: the [adw-gtk3](https://github.com/lassekongo83/adw-gtk3) theme, for GTK 3 applications to follow, and GTK 4 with libadwaita for Python (package `python3-gobject`, which a GNOME session has) for the window of `gui`.

## Quick start

```sh
git clone <this repository>
cd gattuccino
./gattuccino configure
```

`configure` asks for each preference in turn, then offers to apply them. Afterwards, log out and back in so that GNOME Shell loads the extensions. To change them later with a window instead, once the theme is installed, see [The window](#the-window).

With the defaults you get Latte for the light style and Mocha for the dark style, with the accent picked in Settings, in the Shell and in applications.

## Commands

| Command | What it does |
|---|---|
| `./gattuccino configure` | Ask for every preference, save them, and offer to apply |
| `./gattuccino configure --flavor frappe --apply` | Change just the preferences given, and apply |
| `./gattuccino apply` | Build and install what the preferences say; remove what they no longer ask for |
| `./gattuccino gui` | Open the window with the preferences (also in the app grid, as *Gattuccino*, once `apply` has run) |
| `./gattuccino sync` | Theme the tools in a terminal for the flavor and accent in use (the extension runs it when the style or the accent changes) |
| `./gattuccino show` | Print the preferences |
| `./gattuccino build --output FOLDER` | Build into a folder and change nothing else |
| `./gattuccino uninstall` | Remove everything and put back the settings that were changed |

## Preferences

Every preference is an option of `configure`, and a line in `~/.config/gattuccino/preferences.ini`.

Seven of them change **while the extensions run**, with no `apply` and no login: `blur-radius`, `blur-background`, `blur-background-radius` (blur extension), `panel-gap` and `panel-radius` (floating-panel extension), and `dock-radius` and `show-apps-icon` (catppuccin-accent extension). Each extension keeps them in settings of its own (GSettings, in the folder of the extension), so `configure` takes effect on them at once, and what is changed in the preferences of an extension, or by any other tool, is what the next `configure` starts from: it reads them back before it asks. The rest are built into the theme, the application colors or the choice of extensions, and need `apply`. A first `apply` that installs an extension puts the values of `preferences.ini` into its settings. They are also in the preferences window of each extension, in Extensions or Extension Manager (the settings button of the extension), each with a button that opens the Gattuccino window for the rest.

| Preference | Values | Default | |
|---|---|---|---|
| `--flavor` | `frappe`, `macchiato`, `mocha` | `mocha` | Flavor of the dark style. Latte is always installed too, for the light style |
| `--accent` | `follow`, or one of the 14 accents | `follow` | `follow` uses the accent picked in Settings > Appearance |
| `--shell-theme` / `--no-shell-theme` | | on | Install the GNOME Shell theme in `~/.themes` |
| `--gtk-theme` / `--no-gtk-theme` | | on | Install the application colors in `~/.config/gtk-4.0` and `~/.config/gtk-3.0` |
| `--flatpak` / `--no-flatpak` | | off | Let Flatpak applications read the application colors |
| `--accent-selection` / `--no-accent-selection` | | off | Use the accent color for what is selected or under the pointer, in the Shell and in applications |
| `--panel-opacity` | `0` to `1` | `1` | Opacity of the top bar |
| `--popup-opacity` | `0` to `1` | `1` | Opacity of popup menus, quick settings and the calendar |
| `--floating-panel` / `--no-floating-panel` | | off | Float the top bar as a rounded bar, docked while a window is near |
| `--panel-gap` | `0` to `12` | `6` | Gap around the floating bar, in pixels |
| `--panel-radius` | `round`, or `0` to `100` | `round` | Corner radius of the floating bar, in pixels |
| `--docked-panel-opacity` | `same`, or `0` to `1` | `same` | Opacity of the floating bar while docked |
| `--dock-like-panel` / `--no-dock-like-panel` | | off | Give the dock of Dash to Dock or Ubuntu Dock the color and opacity of the top bar |
| `--dock-radius` | `dock`, `round`, or `0` to `100` | `dock` | Corner radius of the dock of Dash to Dock: `round` is as round as the floating top bar, `dock` keeps the radius Dash to Dock draws |
| `--show-apps-icon` | `default`, `gnome`, or an `.svg` or `.png` file, with `{flavor}` for the flavor in use | `default` | Icon of the Show Applications button of the dock of Dash to Dock: `default` is the Catppuccin icon of the flavor in use that comes with the extension, `gnome` keeps the one GNOME draws |
| `--blur` / `--no-blur` | | off | Blur the desktop behind the top bar, popup menus and the dock, and the wallpaper behind the overview and on the lock screen |
| `--blur-radius` | `0` to `100` | `32` | How far the blur behind the top bar, menus and dock reaches, in pixels |
| `--blur-background` / `--no-blur-background` | | on | Blur the wallpaper behind the overview and on the lock screen |
| `--blur-background-radius` | `0` to `100` | `32` | How far the blur of that wallpaper reaches, in pixels (GNOME's own on the lock screen is 90) |
| `--tool-fzf` / `--no-tool-fzf` | | off | Theme [fzf](https://github.com/junegunn/fzf) with Catppuccin; it follows the flavor and the accent |
| `--tool-ghostty` / `--no-tool-ghostty` | | off | Theme [Ghostty](https://ghostty.org) with Catppuccin, light and dark; it follows the flavor and the accent |
| `--tool-gnome-text-editor` / `--no-tool-gnome-text-editor` | | off | Theme GNOME Text Editor with Catppuccin, light and dark; it follows the flavor and the accent |
| `--tool-lazygit` / `--no-tool-lazygit` | | off | Theme [lazygit](https://github.com/jesseduffield/lazygit), the terminal interface of git, with Catppuccin; it follows the flavor and the accent |
| `--tool-lazyvim` / `--no-tool-lazyvim` | | off | Theme [LazyVim](https://www.lazyvim.org), the distribution of Neovim, with Catppuccin, light and dark; it follows the style, the flavor and the accent (its cursor and current line number) |
| `--tool-papirus` / `--no-tool-papirus` | | off | Theme the folders of the [Papirus](https://github.com/PapirusDevelopmentTeam/papirus-icon-theme) icon theme with Catppuccin, if the Catppuccin folders of papirus-folders are in it; they follow the flavor and the accent |
| `--tool-ptyxis` / `--no-tool-ptyxis` | | off | Theme [Ptyxis](https://gitlab.gnome.org/chergert/ptyxis), the terminal of GNOME, with Catppuccin, light and dark; it follows the flavor and the accent |
| `--tool-starship` / `--no-tool-starship` | | off | Theme [Starship](https://starship.rs), the prompt, with Catppuccin: its configuration is written again with the palette of the flavor and the accent in use |
| `--tool-bat` / `--no-tool-bat` | | off | Theme [bat](https://github.com/sharkdp/bat) with Catppuccin; it follows the flavor |
| `--tool-btop` / `--no-tool-btop` | | off | Theme [btop](https://github.com/aristocratos/btop) with Catppuccin; it follows the flavor and the accent |
| `--tool-claude-code` / `--no-tool-claude-code` | | off | Theme [Claude Code](https://claude.com/claude-code) with Catppuccin; it follows the flavor and the accent (its brand color), and the style of the desktop |
| `--tool-dircolors` / `--no-tool-dircolors` | | off | Write `~/.dircolors` with Catppuccin, the colors of `ls` and of the tools that read `LS_COLORS` (eza, fd, tree); folders are in the accent, and every new shell follows the flavor and the accent |
| `--tool-eza` / `--no-tool-eza` | | off | Theme [eza](https://github.com/eza-community/eza) with Catppuccin; it follows the flavor and the accent |
| `--shell-version` | `auto`, or a version | `auto` | GNOME Shell version to build the theme for |

The accents are `rosewater`, `flamingo`, `pink`, `mauve`, `red`, `maroon`, `peach`, `yellow`, `green`, `teal`, `sky`, `sapphire`, `blue` and `lavender`.

Some examples:

```sh
# Frappé for the dark style (Latte stays the light one), everything else unchanged
./gattuccino configure --flavor frappe --apply

# Translucent popups, and a translucent floating bar that turns solid when it docks
./gattuccino configure --popup-opacity 0.8 --floating-panel \
    --panel-opacity 0.7 --docked-panel-opacity 1 --apply

# Always mauve, whatever is picked in Settings
./gattuccino configure --accent mauve --apply

# Only the application colors, also for Flatpak applications
./gattuccino configure --no-shell-theme --flatpak --apply

# The accent color on selected sidebar rows and highlighted menu items
./gattuccino configure --accent-selection --apply
```

## The window

`./gattuccino gui`, or *Gattuccino* in the app grid once `apply` has run, opens a window with the same preferences as `configure`, in groups (Colors, Top bar, Dock, Blur, Install) with a row for each. The ones the extensions change while they run are marked *live* and take effect as the row is changed; the rest are saved as they are changed, and the Apply button, which counts them, builds and installs what they say, with the log of it in a dialog. Coming back to the window reads the extensions' settings again, so a change made in one of their own windows shows. The preferences of each extension, in Extensions or Extension Manager, have a button that opens it.

## What is installed where

| What | Where | When |
|---|---|---|
| Shell themes, named `gattuccino-FLAVOR-ACCENT`, for Latte and the dark flavor | `~/.themes` | `shell-theme` is on |
| `gtk.css`, `gattuccino-latte.css`, `gattuccino-FLAVOR.css` and `gattuccino-accent.css` | `~/.config/gtk-4.0`, `~/.config/gtk-3.0` | `gtk-theme` is on |
| `gattuccino-selection.css` | `~/.config/gtk-4.0`, `~/.config/gtk-3.0` | `gtk-theme` and `accent-selection` are on |
| `gattuccino-dock.css`, in each shell theme | `~/.themes` | `shell-theme` and `accent-selection` are on |
| `gattuccino-lock.css`, in each shell theme | `~/.themes` | `shell-theme` and `accent-selection` are on |
| Extension `catppuccin-accent@gattuccino`, with its settings (`schemas`) | `~/.local/share/gnome-shell/extensions` | `shell-theme` or `gtk-theme` is on |
| Extension `floating-panel@gattuccino`, with its settings | `~/.local/share/gnome-shell/extensions` | `shell-theme` and `floating-panel` are on |
| Extension `blur@gattuccino`, with its settings | `~/.local/share/gnome-shell/extensions` | `shell-theme` and `blur` are on |
| `org.gattuccino.Preferences.desktop`, and its icon under `hicolor` | `~/.local/share/applications`, `~/.local/share/icons` | always |
| `gattuccino.tmTheme` of bat, and `60-gattuccino-bat.conf` | `~/.config/bat/themes`, `~/.config/environment.d` | `tool-bat` is on |
| `gattuccino.theme` of btop, and its `color_theme` line in `btop.conf` | `~/.config/btop` | `tool-btop` is on |
| `gattuccino.json` of Claude Code, and `theme` in its `settings.json` | `~/.claude` (`$CLAUDE_CONFIG_DIR`) | `tool-claude-code` is on |
| `.dircolors` | `~` | `tool-dircolors` is on |
| `gattuccino`, `gattuccino-light` and `gattuccino-dark` of Ghostty, and a `config-file` line in its configuration | `~/.config/ghostty` | `tool-ghostty` is on |
| `gattuccino.xml` and `gattuccino-dark.xml` of GNOME Text Editor, and its `style-scheme` | `~/.local/share/gtksourceview-5/styles` | `tool-gnome-text-editor` is on |
| `gattuccino.yml` of lazygit, and `LG_CONFIG_FILE` | `~/.config/lazygit`, `~/.config/environment.d` | `tool-lazygit` is on |
| `gattuccino.lua` of LazyVim | `~/.config/nvim/lua/plugins` | `tool-lazyvim` is on |
| Links to the folders of Papirus (`Papirus`, `Papirus-Dark`, `Papirus-Light`) | `~/.local/share/icons` | `tool-papirus` is on |
| `starship.toml` (your Starship configuration, with the palette added), and what it replaced | `$STARSHIP_CONFIG`, or `~/.config` | `tool-starship` is on |
| `Gattuccino.palette` of Ptyxis | `~/.local/share/org.gnome.Ptyxis/palettes` | `tool-ptyxis` is on |
| `theme.yml` of eza | `$EZA_CONFIG_DIR`, or `~/.config/eza` | `tool-eza` is on |
| `gattuccino.rc` of fzf, and `60-gattuccino-fzf.conf` | `~/.config/fzf`, `~/.config/environment.d` | `tool-fzf` is on |
| Preferences, and a record of what was changed | `~/.config/gattuccino` | always |
| The downloaded GNOME Shell stylesheets | `~/.cache/gattuccino` | `shell-theme` is on |

`apply` also changes a few settings, and remembers what they were:

- with `shell-theme` on, the theme selected in User Themes;
- with `gtk-theme` on, the GTK 3 theme, set to `adw-gtk3` or `adw-gtk3-dark` (for the current style) if it is installed;
- with `flatpak` on, the folders Flatpak applications may read;
- with `tool-ptyxis` on, the palette of each profile of Ptyxis;
- with `tool-gnome-text-editor` on, the style scheme of GNOME Text Editor;
- with `tool-claude-code` on, the `theme` of Claude Code.

A `gtk.css` of your own is kept as `gtk.css.before-gattuccino`. `uninstall` puts all of this back, and so does turning the preference off again.

`apply` never overwrites or removes a theme folder that it did not create.

## The accent color

GNOME Settings offers nine accent colors, and GNOME Shell and libadwaita turn each into a fixed color of their own. With `accent` set to `follow`, each stands for a Catppuccin accent instead:

| Picked in Settings | blue | teal | green | yellow | orange | red | pink | purple | slate |
|---|---|---|---|---|---|---|---|---|---|
| Catppuccin accent | blue | teal | green | yellow | peach | red | pink | mauve | lavender |

A Shell theme cannot change its accent by itself, so nine themes are installed for each of the two flavors, one per accent, and the `catppuccin-accent` extension switches between them when you pick another accent. It also rewrites `gattuccino-accent.css` for applications, and the swatches in Settings show the Catppuccin colors. GTK reads those stylesheets only when an application starts, so a window that is open keeps the colors it has until it is opened again. Nautilus goes on running when its last window is closed, and every window it opened after would have the old colors too: when the style or the accent changes, and when its last window is closed, `gattuccino sync` ends a Nautilus that has no window, started before the stylesheets changed, and is not copying files (it has read and written nothing on disk for half a second); it starts again, with the new colors, when it is next needed.

- The Shell changes at once. Applications show the new accent the next time they are started.
- The extension only switches between themes whose names differ by the flavor and accent at the end, and only rewrites the files this project wrote. Any other theme you select in User Themes is left alone.
- Red and peach are also the palette's error and warning colors: with one of them as accent, the two look the same.

To use an accent that is not in the picker, such as `sky` or `rosewater`, set it with `--accent`. Only that accent is then installed, for both flavors, and the picker in Settings has no effect on it.

## Selected and hovered things

Everywhere something is selected or sits under the pointer, GNOME draws it as a shade of the text color: a selected sidebar row, an item in a menu, a day in the calendar, an icon in the overview, a button in the top bar. `accent-selection` makes all of that a shade of the accent instead, in the Shell and in applications alike:

```sh
./gattuccino configure --accent-selection --apply
```

Two strengths, so that a hover does not read as a second selection:

| Drawn with | Where |
|---|---|
| The accent itself, with the flavor's `base` color on top | A selected sidebar row, the selected window in the window switcher |
| A tint of the accent: a fifth of it, or a third while pressed | The item under the pointer or picked out by the keyboard in a menu, and a hovered row, overview icon, search result, calendar day, dock icon, quick settings button or top bar button |

Only the two states that mean "this one" take the accent itself, because only there is the text ours to color with it. Everything else is tinted and keeps the text color it had. Menus in particular: their text belongs to the application, and some applications (Chromium and the browsers built on it, among them Brave) draw their own on top of whatever is behind it, which the accent itself left without contrast.

In the dock of Dash to Dock the tint marks the application in focus as well as the icon under the pointer, and the windows and notification counters take the accent itself. See [Dash to Dock](#dash-to-dock) below.

In applications this is a small stylesheet of its own, `gattuccino-selection.css`, in `~/.config/gtk-4.0` and `gtk-3.0`. This is the one place where the application colors are rules and not just colors. It names the accent through the variables of `gattuccino-accent.css` instead of spelling it out, so it keeps up with the accent on its own. The flavor files import it, not `gtk.css`: the `catppuccin-accent` extension therefore never touches it, and turning the preference on needs no logging out, only restarting the applications.

The same stylesheet also names the color of selected text without any transparency in it. GNOME tints selected text with a fraction of the accent over whatever is behind, and GTK composites that when it paints. Chromium, and the browsers built on it, do not let GTK paint: they ask it for the color and drop the transparency, which left the full accent behind their own text, and in Brave made the selected URL in the address bar unreadable. The composited color is named here instead, so there is no transparency to drop. The text color is named with it, because GNOME draws selected glyphs transparent and lets the text painted underneath show through the tint: an opaque background on its own would cover the text rather than tint it. Since this rides in the same file, it needs `accent-selection` on, although the problem it fixes has nothing to do with the preference.

In the Shell it is part of the theme, built from four more edits to GNOME's own stylesheet. Almost everything that highlights goes through one of its Sass mixins, so those edits reach the whole desktop, menus included; the window switcher colors its own selection and is changed separately. GNOME's own `st-mix` does the mixing when the Shell loads the theme, so a tint still composites over whatever is behind the widget, a translucent top bar included.

Left deliberately alone: the parts that are not about selection at all, such as scrollbars and the red window-close button.

One limit: in GTK 3 applications the *selected* row keeps its own color. GTK 3 has no way for a stylesheet to match a selected row, so only the hover and the menu items follow there.

## Light and dark

Latte and the dark flavor of the `flavor` preference are always installed together, and the style picked in *Settings > Appearance* chooses between them: *Default* gives Latte, *Dark* gives the dark flavor. The `catppuccin-accent` extension makes the switch, so it happens as soon as you change the style:

- the Shell changes at once;
- `gtk.css` is pointed at the colors of the other flavor, and the GTK 3 theme switches between `adw-gtk3` and `adw-gtk3-dark`. As with the accent, applications show the new colors the next time they are started.

`apply` no longer sets the style itself: it builds and selects the flavor for the style you have picked.

This is also why the accent swatches in *Settings > Appearance* can look inverted if you switch the style from inside Settings, over and over: the light accent colors with the dark style and the other way round. GTK 4 reads `~/.config/gtk-4.0/gtk.css` once, when an application starts, and does not read it again when it changes, nor the files it imports. The swatches take their colors from the flavor files, so a Settings window that was started in one style keeps that style's swatches after the style is switched, while libadwaita flips its own light and dark colors at once. Every application started afterwards, and Settings itself once it is restarted, has the right ones. Nothing is wrong with the files, and there is no way to have a running GTK 4 application follow them.

Latte is built from GNOME Shell's light stylesheet, the dark flavors from its dark one. As in GNOME itself, the overview and on-screen displays stay dark in Latte; they use Latte's text color as their background.

## The floating bar

With `floating-panel` on, the top bar floats as a rounded bar, and goes back to a normal full-width bar while a window on the current workspace is maximized, tiled, or close to it. `docked-panel-opacity` gives it another opacity in that state, for instance `1` for a solid bar under maximized windows.

The bar slides between the two states instead of jumping. GNOME Shell cross-fades what it paints, the color and the corners, and the extension slides the bar over the same time, which it asks the theme for (`transition-duration` on the panel, 250ms in GNOME's own stylesheet), so the two halves of the change finish together. The gap above the bar is the one part that still changes in one step: it belongs to the work area, and animating it would resize every maximized window on every frame, so the bar is held back by a translation, which nothing else measures, and slides from there. With animations turned off in GNOME, the change happens at once.

A theme cannot know where windows are: the `floating-panel` extension tells it. To stop the bar from floating for a while without changing anything else:

```sh
gnome-extensions disable floating-panel@gattuccino
```

## Dash to Dock

[Dash to Dock](https://micheleg.github.io/dash-to-dock/), and Ubuntu Dock, which is the same extension, draw the dock with the Shell theme's style for the dash of the overview. So the dock already has the Catppuccin colors, as long as *Use built-in theme* is off in the extension's settings (Appearance).

By default the dock therefore looks like the overview's dash. With `dock-like-panel` on, it takes the color and opacity of the top bar instead (`panel-opacity`), with icons and running dots to match. The dash of the overview itself is not changed.

`dock-radius` sets the corners of the dock: `round` gives it the same pill shape as the floating top bar, a number is a radius in pixels, and `dock` (the default) leaves the radius Dash to Dock draws. It is a setting of the `catppuccin-accent` extension, which puts it on the dock while it runs, so a change is seen at once; it works with or without `dock-like-panel`, and the blur behind the dock follows the new corners. The extension also gives a round dock some room at its ends, so that the first and the last icon clear the curve, and leaves a dock extended over the whole edge of the screen square.

`show-apps-icon` is the icon of the Show Applications button of the dock. By default (`default`) it is the Catppuccin icon of the flavor in use that comes with the `catppuccin-accent` extension (a grid of nine rounded squares in the colors of the flavor), and it changes as the style does, your dark flavor in the dark style and Latte in the light one, so there is nothing to give. `gnome` keeps the icon GNOME draws, and an `.svg` or `.png` file of your own is only for another icon than that: with `{flavor}` in its name, as in `~/icons/apps-{flavor}.svg`, it is the file of the flavor in use, and a flavor with no file gets GNOME's. It is a setting of the extension, which puts the icon on the button while it runs, and again each time Dash to Dock makes the button for another size of icon, so a change is seen at once. Because the name the Shell asks for ends in `-symbolic`, which makes it paint an icon in the color of the text, the icon is drawn as the file is, in its own colors: one that is meant to take the color of the text, black on transparent, should be given the color you want in the file. The overview's own dash keeps GNOME's.

The icons that come with the extension are `show-apps-latte.svg`, `show-apps-frappe.svg`, `show-apps-macchiato.svg` and `show-apps-mocha.svg`, in the `icons` folder of `extensions/catppuccin-accent@gattuccino`. They are drawn on whole pixels for the 48 pixel icons of the dock, and so on 96 pixels on a screen scaled to 200%, which is what keeps their edges sharp; an icon of your own is sharpest as an SVG, or as a PNG of 256 by 256 pixels. If the file you chose has gone, the dock has GNOME's icon, and `configure` can still be used to choose another.

With `accent-selection` on, the dock also follows the accent: the icon of the application in focus and the icon under the pointer take a light, translucent accent, and the windows counter indicators and the notification counter the accent itself. As in Dash to Dock's own look, focused and hovered icons are drawn the same way, so it is the counter indicator below the icon that marks the focused one. The dash of the overview is again left as it is.

For the theme to decide, leave these as they are by default in the extension's settings: *Use built-in theme* off, *Customize the dash color* off, *Customize opacity* on *Default*, and *Customize windows counter indicators* off. Any of them replaces the theme's color, opacity or indicator color with the extension's own.

The stylesheet of an extension outranks any Shell theme, whatever the theme says, and Dash to Dock states the highlight of a focused and of a hovered icon, the color of the notification counter, and the separator in its own. So the accent for the dock cannot be part of the theme: it is a stylesheet of its own, `gattuccino-dock.css`, built next to each theme's stylesheet and loaded by the `catppuccin-accent` extension, which is an extension stylesheet in turn. There `!important` is what gets ahead of Dash to Dock, and it is the one place in this project that uses it. The separator stays a white overlay, faint on the light bar of Latte.

The lock screen gets the accent the same way, and for a reason of its own: GNOME Shell runs the lock screen with its own stylesheet, not the theme's, which is put away when the screen is locked and back when it is unlocked. `gattuccino-lock.css` is built next to the dock's, and the `catppuccin-accent` extension, which stays loaded while the screen is locked, keeps it loaded. It gives the password field the accent for its focus ring, its insertion point and its selected text.

## Blur

With `blur` on, the desktop is blurred behind the surfaces it shows through: the top bar, popup menus (panel menus, quick settings, the calendar), the overview and, with `dock-like-panel` on, the dock. It blurs whatever is actually behind them, windows included, and follows their shape, so the rounded ends of the floating bar and the rounded corners of a menu stay rounded.

The overview works differently from the other surfaces. GNOME fills it with a solid color, and the blur extension turns it into glass, translucent over the blurred wallpaper, only while that blur is running: with `blur-background` off, or its radius at 0, or the extension disabled, the overview is as solid as GNOME makes it. That matters, as a translucent overview with nothing opaque behind it shows what the screen held before and ghosts the icons and the text in it. What shows through is the wallpaper, dimmed a little so that the names under the application icons stay legible over a bright one. The wallpaper is the picture set in the desktop background settings, drawn behind the overview and blurred for each monitor, so windows are never part of it. A wallpaper that is a slideshow is not a single picture, so there the overview is left as GNOME makes it.

`blur-background` turns that part off on its own, and with it the lock screen's, leaving both as GNOME makes them while the bar, menus and dock keep their blur. It is worth reaching for if the overview misbehaves on your machine: it is a setting of the extension and takes effect at once. `blur-background-radius` sizes the blur of the overview and of the lock screen by itself, apart from `blur-radius`, which is for the bar, the menus and the dock.

`blur-radius` says how far the blur behind the bar, menus and dock reaches, 32 pixels by default, and 0 turns it off; it is a setting of the extension, so a change is seen at once; a larger radius is softer and shows less of what is behind. The colors of the surfaces are the theme's and are not touched: the blur is behind them, and changes nothing in front of them.

Blur is only worth anything where something shows through, so `blur` goes with `panel-opacity` and `popup-opacity` below 1. A surface that is solid is left alone, which means the floating bar is blurred while it floats and not once it has docked, if `docked-panel-opacity` is 1. The bar in the overview, where GNOME paints no background at all, is left alone too.

A stylesheet cannot blur anything, so this is the one effect that is not the theme's doing alone: the `blur@gattuccino` extension does the work, and how far (`blur-radius`, `blur-background-radius`, and whether the wallpaper is blurred at all) is its own setting, changed while it runs. The theme says nothing of it. To stop blurring for a while without changing anything else:

```sh
gnome-extensions disable blur@gattuccino
```

This covers what [Blur my Shell](https://github.com/aunetx/blur-my-shell) is usually installed for, and does the same work as its dynamic blur, so it is not needed alongside this: a copy of what is behind each blurred surface is drawn and blurred on every frame it changes. It is work for the graphics card, so a weak machine may feel it; `--no-blur` takes it all away again.

## Tools in a terminal

Catppuccin for the tools you use in a terminal, which follow the flavor and the accent of the theme: the style picked in *Settings > Appearance* chooses Latte or your dark flavor, the accent follows the picker or stays the one you chose, and the tools change with them. Each tool is a preference of its own, `tool-NAME`, off by default: `configure` asks only about the tools it finds on the machine, and the window has a switch for each. They take effect at once, with no `apply`, and turning one off takes away what was written.

What is written is marked as this project's (its first line says so), and a file of your own that was there is never lost: it is kept beside it as `NAME.before-gattuccino`, as it is, and put back when the tool is turned off or on `uninstall`. A symlink, say into a dotfiles repository, is moved aside as a link and never written through.

When the style or the accent is changed, the `catppuccin-accent` extension runs `gattuccino sync`, which writes the theme of the flavor and accent in use for the tools that are wanted. It is told what to run by a setting of its own (`sync-command`), which is empty while no tool is wanted. Tools that are already running keep the colors they started with: a new run picks up the change.

- **bat** finds a theme by the name of its file among the `.tmTheme` files of `themes` in its configuration folder (`~/.config/bat`), once `bat cache --build` has put it in its cache, and takes the name from `--theme` in its configuration file or from `BAT_THEME` in the environment, which wins. The themes are the ones of the [official Catppuccin port](https://github.com/catppuccin/bat), one for each flavor, unchanged (they are in `data/tools/bat`, under their MIT license). The port has no accent, and a theme of bat has no place for one, so bat follows the flavor only. The one in use is written to `themes/gattuccino.tmTheme`, the cache is built again (about a third of a second) whenever the file changes, and a file of `environment.d` (`60-gattuccino-bat.conf`) puts `BAT_THEME=gattuccino` in the session at login, as it does for fzf below, with the same first login to wait for. Your own configuration file, which may be a symlink into a dotfiles repository, is not touched: the variable wins over its `--theme`. `configure` says when a `BAT_THEME` of your own shell is set, which would win in turn. Shells that were started with the variable keep it until the next login, and bat warns about a theme it does not know, so when the tool is turned off the theme file is left where it is until then, and goes at the next sync after the login.
- **btop** reads a theme by name from `btop.conf`, among the files of `themes` in its configuration folder (`~/.config/btop`). The themes are the ones of the [official Catppuccin port](https://github.com/catppuccin/btop), one for each flavor, unchanged (they are in `data/tools/btop`, under their MIT license). The port has no accent, so `hi_fg` (the keys that are highlighted) and `selected_fg` (the selected line), where it has blue, take the accent in use. The theme in use is written to `themes/gattuccino.theme`, and btop is made to ask for it by that name. `btop.conf` is btop's own file, which holds all your settings and which btop writes back whenever one is changed, so only its `color_theme` line is touched: the value it had is remembered (in `~/.config/gattuccino/state.json`) and put back when the tool is turned off or on `uninstall`, and a `btop.conf` that has no such line gets one, and loses it again. `configure` says what the line was. A `btop.conf` that is a symlink, into a dotfiles repository say, is never written through: the theme is written all the same, and you are told to put `color_theme = "gattuccino"` in the file it points to. A btop that is already running keeps the colors it started with.
- **Claude Code** reads custom themes from the folder `themes` of its configuration (`~/.claude`, or `$CLAUDE_CONFIG_DIR`): a JSON file with a `base` (`dark` or `light`) and the `overrides` of the colors it changes, chosen by `"theme": "custom:NAME"` in `settings.json`. There is no official Catppuccin port for it, so the theme is made here from the palette, for all 72 colors Claude Code lets a theme set: the accent is its brand color (the name of Claude, the spinner, the mascot), prompts and suggestions are blue, success, error and warning are green, red and yellow, the backgrounds of diffs are those colors in a little of the base, and messages sit on `surface0`. A theme has one base, so there is one file, `gattuccino.json`, which is the flavor in use (Latte on `light`, the others on `dark`) and is written again as the style or the flavor changes; Claude Code watches the folder. `theme` in `settings.json` is pointed at `custom:gattuccino`, and what it was is remembered (in `~/.config/gattuccino/state.json`) and put back when the tool is turned off or on `uninstall`, unless you have chosen another since. A `settings.json` that is a symlink, or is not valid JSON, is not edited: `configure` says what to set, or choose the theme with `/theme`. Whether a session that is already open takes the change of file at once is Claude Code's own matter; a new session does.
- **dircolors** turns a file of colors into `LS_COLORS`, which `ls`, eza, fd, tree and the completion of zsh read. On Fedora, `/etc/profile.d/colorls.sh` runs it in every interactive shell (zsh too, through `/etc/zshrc`) on the first of `~/.dir_colors.$TERM`, `~/.dircolors.$TERM`, `~/.dir_colors` and `~/.dircolors` that is there, so `~/.dircolors` is written with the colors of the flavor in use: folders in the accent (bold), links in sky, executables in green, archives in red, pictures in mauve, sound and video in pink, documents in lavender, leftovers such as `*~` and `.bak` in overlay0. There is no official Catppuccin port for it. Every new shell has the colors; a shell that is open keeps the ones it started with. A file of your own is moved aside and put back when the tool is turned off; one of the files read before it, when there is one, wins, and `configure` says so. With it on, eza's folders are in the accent through `LS_COLORS` too, so the note about `LS_COLORS` is not given. On a system that does not run `dircolors` for you, add `eval "$(dircolors ~/.dircolors)"` to your shell's configuration.
- **Starship** reads one configuration file (`$STARSHIP_CONFIG`, or `~/.config/starship.toml`) on every prompt, and colors by the names of a palette: `palette = 'NAME'` at the top, and a table `[palettes.NAME]`, which styles such as `fg:mauve` use. That file is written again: your configuration, with `palette` set to `gattuccino`, a palette this adds: the colors of the flavor in use, under the names of the official Catppuccin palette (they are built from the palette of this project), and `accent`, the accent in use, for a style that asks for it (`fg:accent`; a configuration that uses only the named colors, like the Catppuccin Powerline preset, does not show the accent). Nothing in your shell changes. What it is made of is the configuration that was there. Yours is often a symlink into a dotfiles repository, which is never written through: the link is moved aside as `starship.toml.before-gattuccino`, the file it led to is the source (remembered in `~/.config/gattuccino/state.json`, as is the path, because the extension runs the sync outside your shell and so without `STARSHIP_CONFIG`), and the link is put back when the tool is turned off. A file that is not a link is moved aside the same way. Run `gattuccino configure` with the link in place the first time, so the source is found. The file is made again as the style, the flavor or the accent changes and at each login, which is when edits to the original reach it: edit the original, and not this file.
- **lazygit** reads `config.yml` in its configuration folder (`~/.config/lazygit`) and every file that `LG_CONFIG_FILE` lists, separated by commas, each over the ones before it. The theme is the one of the [official Catppuccin port](https://github.com/catppuccin/lazygit) (its mergeable themes, in `data/tools/lazygit`, under their MIT license), which has a file for each flavor and accent, so nothing is changed in it. The one in use is written to `~/.config/lazygit/gattuccino.yml`, and `LG_CONFIG_FILE` is set to your `config.yml` and that file in a file of `~/.config/environment.d`, which the session reads at login: every shell has it, without a line in your shell configuration, and your `config.yml`, which may be a symlink into a dotfiles repository, is not touched. It is read again as the style, the flavor or the accent changes: a new lazygit has the new theme at once. lazygit does not start when a file it is told of is missing, so an empty `config.yml` is made if there is none (lazygit would make it at its first run), and when the tool is turned off the theme is left, empty, until your shells have lost the variable, at the next login. If your shell already sets `LG_CONFIG_FILE`, `configure` says so: add the theme to its list, last.
- **LazyVim** loads every file of `lua/plugins` in the configuration of Neovim (`~/.config/nvim`) as plugin specs, merged with its own, and has the plugin of the [official Catppuccin port](https://github.com/catppuccin/nvim) in them. One file is written, `lua/plugins/gattuccino.lua`, with the options of that plugin and nothing of its code changed: `flavour = "auto"`, with Latte for a light `background` and your dark flavor for a dark one, which Neovim takes from the terminal (Ghostty and Ptyxis follow the style of the desktop), so the editor is in Latte or in the dark flavor as the style is, and a Neovim that is open follows when the terminal tells it; and the accent for the cursor and the number of the current line, where the port has rosewater and lavender. A Neovim that is started has a new flavor or accent as soon as they change in gattuccino (`:Lazy reload catppuccin` for one that is open). Neovim 0.12 has a colorscheme of its own called `catppuccin` (Latte and Mocha only, with none of the flavors you pick), which `:colorscheme catppuccin` would use instead of the plugin: the file loads `catppuccin-nvim`, the name the plugin renamed its colorscheme to. A configuration that is a symlink, or has `lua` or `plugins` as one, is never written through: `configure` prints the file to put in the folder it points to. LazyVim is taken to be there when `~/.config/nvim/lazyvim.json` is.
- **Papirus** has the folders of the [Catppuccin port](https://github.com/catppuccin/papirus-folders) in it, once its `src` is copied into the theme: `folder-cat-FLAVOR-ACCENT-*.svg` in `places` of each size, and a link without the color in its name, `folder.svg`, that says which is in use. The script `papirus-folders -C cat-mocha-teal` moves those links, and has to be root to do it when the theme is in `/usr/share/icons`. So the theme of the system is not touched: the folder `~/.local/share/icons/Papirus` (and `Papirus-Dark` and `Papirus-Light`, when they are there) is made with only those links in it, pointing at the files of the theme of the system for the flavor and the accent in use, and the links of the theme that lead to them (Nautilus asks for `inode-directory`, which the theme links to `folder`, for a hidden folder or one with no icon of its own, and for `folder-publicshare` for Public), so those are colored too. GTK looks for an icon in the folders of a theme in the order of the search path, yours first, so those are the ones that show, with no root and nothing copied; the theme of the system is what shows again when the tool is turned off. The flavor is the one in use (Latte on the light style, the dark one on the dark style) and the accent is the one in use, so the folders follow both. GTK looks at the folders of a theme again only when something asks it for an icon, so a window that is open, and Nautilus, which goes on running with no window, would keep the colors they have until they are started again: when the links change, the icon theme is set to another Papirus for 0.4 seconds and back, which makes every application load the icons again (the icons flicker for a moment; nothing is done when the links did not change, or when your icon theme is not a Papirus). It works only when the Catppuccin folders are in your Papirus (`configure` says when they are not, or when your icon theme is not one of Papirus), and a Papirus of your own in `~/.local/share/icons` or `~/.icons` is left alone. The icon theme in use is never changed.
- **eza** reads `theme.yml` in its configuration folder (`$EZA_CONFIG_DIR`, or `~/.config/eza`). The themes are the ones of the [official Catppuccin port](https://github.com/catppuccin/eza), one for each flavor and accent, unchanged (they are in `data/tools/eza`, under their MIT license), and the one in use is copied in. eza has no other place to keep a theme, so one that you wrote is moved aside as above.

  **`LS_COLORS` wins over the theme.** eza reads the `LS_COLORS` variable too, and gives it priority over `theme.yml`, kind by kind. Fedora sets it in every shell (`/etc/profile.d/colorls.sh`, with `di=01;34` and the like), so folders, symlinks and executables are drawn in plain ANSI colors, those of your terminal's palette, whatever the flavor and the accent. That includes the accent itself, which is the color of folders. `EZA_COLORS` does not get round it. `configure` says so when eza is turned on and `LS_COLORS` is set in your shell. To let the theme show, clear the variable for eza only, in your aliases:

  ```sh
  alias ls='LS_COLORS= eza --icons'
  ```

  or for every program started from the shell, in your shell's configuration, after the system's (`~/.zshrc`, or the file it sources your aliases from):

  ```sh
  unset LS_COLORS
  ```

  GNU `ls`, `fd` and the like then use their built-in colors, which for folders are the same bold blue. To keep them in the colors of your own choice instead, put a `~/.dircolors` there: Fedora reads it, at login, to build `LS_COLORS`, and eza then follows it and not its theme.

- **fzf** reads its default options from the file `FZF_DEFAULT_OPTS_FILE` names (fzf 0.58 and later). The colors are the ones of the [official Catppuccin port](https://github.com/catppuccin/fzf), one file for each flavor, unchanged (they are in `data/tools/fzf`, under their MIT license). The port has no accent, so the `prompt` and the `pointer`, where it has mauve and rosewater, take the accent in use. The file is written to `~/.config/fzf/gattuccino.rc`, and a file of `environment.d` (`60-gattuccino-fzf.conf`) points `FZF_DEFAULT_OPTS_FILE` at it: the session reads that at login, so every shell has the variable without a line in its configuration, and the first time you have to log out and back in. systemd's user manager, which reads that file, is kept running if you log back in within ten seconds of logging out, and would then never see it: so gattuccino asks it to read the file again (`systemctl --user daemon-reload`) as it writes it, and the next login has the variable whatever happened before. After that a new fzf has the new flavor and accent as soon as they change. `configure` says so, and also says when the colors cannot show: an fzf older than 0.58, or a `FZF_DEFAULT_OPTS` in your shell with `--color` in it, which fzf reads after the file, so that its colors win. Take the colors out of it, or the line of your shell configuration that sources a Catppuccin theme, to let this one show. Shells that were started with `FZF_DEFAULT_OPTS_FILE` keep it until the next login, and fzf stops with an error for an options file that is not there, so when the tool is turned off the file is left empty until then, and goes at the next sync after the login.

- **Ghostty** reads `config.ghostty` in its configuration folder (`~/.config/ghostty`), and themes from the folder `themes` next to it. The themes are the ones of the [official Catppuccin port](https://github.com/catppuccin/ghostty), one for each flavor, unchanged (they are in `data/tools/ghostty`, under their MIT license). The port has no accent, so the `cursor-color`, where it has rosewater, takes the accent in use. Both styles are written at once, Latte as `themes/gattuccino-light` and your dark flavor as `themes/gattuccino-dark`, with `theme = light:gattuccino-light,dark:gattuccino-dark` in a file of this project's, `gattuccino`, next to the configuration. Ghostty follows the style of the desktop by itself, so it changes between light and dark as soon as you switch the style in Settings, with no help; a change of flavor or of accent is a change of the files, and `gattuccino sync` asks a Ghostty that is already running to read its configuration again (its `reload-config` action; one that is not running is left alone, as asking it would start it), or press `Ctrl+Shift+,`. Your own configuration is touched in one place, by one line, `config-file = ?gattuccino`, which Ghostty reads after everything else in the file, so that the `theme` of gattuccino is the one that counts whatever your file has; the line is taken away again when the tool is turned off or on `uninstall`, and a configuration that did not exist is made for it and removed. `configure` says when your file has a `theme` of its own, which stays but is overridden. A `config.ghostty` that is a symlink, into a dotfiles repository say, is never written through: the themes are written all the same, and you are told to put the line in the file it points to.

- **GNOME Text Editor** colors text with a GtkSourceView style scheme: the one its `style-scheme` setting names, found among the `.xml` files of `~/.local/share/gtksourceview-5/styles`, and, while its `style-variant` is `follow`, the dark or the light variant that the scheme names for the style of the desktop. The schemes are the ones of the [official Catppuccin port](https://github.com/catppuccin/gnome-text-editor), one for each flavor (they are in `data/tools/gnome-text-editor`, under their MIT license), with three changes: each gets an id and a name of its own, the variant it names, and the accent, which the port does not have, for the cursor (where it has rosewater) and the number of the current line (lavender). Two schemes are written, `gattuccino` of Latte, which names `gattuccino-dark` of your dark flavor as its dark variant, and the other way round, so that the editor changes between them as the style of the desktop is switched, with no help. `style-scheme` is pointed at the first, and what it was is remembered (in `~/.config/gattuccino/state.json`) and put back when the tool is turned off or on `uninstall`; if you have chosen another scheme by hand since, it is left as you set it. `configure` says when `style-variant` is `light` or `dark`, which keeps the editor in that style whatever the desktop does. A window that is already open may keep its colors until it is opened again.
- **Ptyxis** keeps its color palette in the settings of each of its profiles (the `palette` key of `org.gnome.Ptyxis.Profile`, a name) and finds palettes by name among the `.palette` files of `~/.local/share/org.gnome.Ptyxis/palettes`. There is no official Catppuccin port for Ptyxis (its own Catppuccin palettes come from [Gogh](https://github.com/Gogh-Co/Gogh)), so the palette is made from the official port for Ghostty, which has the colors the Catppuccin terminals share: the sixteen colors, the background and the foreground. The cursor takes the accent in use. Both styles are in one palette, `Gattuccino`, with Latte as its light scheme and your dark flavor as its dark one, and Ptyxis chooses between them by itself as the style of the desktop is switched. Every profile is pointed at it, and the palette each one had is remembered (in `~/.config/gattuccino/state.json`) and put back when the tool is turned off or on `uninstall`; a profile whose palette you have changed since is left as you set it. Ptyxis reads its palettes when it starts, and it stays running in the background after its last window is closed (as the process `ptyxis --gapplication-service`), so a change of flavor or of accent is seen only once that has quit and Ptyxis is started again; switching between light and dark needs no restart, as the palette has both. A Ptyxis whose `interface-style` is `light` or `dark` is kept in that style whatever the desktop does: `configure` says so, and `gsettings set org.gnome.Ptyxis interface-style system` makes it follow the desktop.

## Flatpak applications

Flatpak applications cannot read `~/.config/gtk-4.0` and `~/.config/gtk-3.0` unless they are allowed to. The `flatpak` preference allows it, read-only, for all applications of your user (`flatpak override --user`), and takes it back when it is turned off.

GTK 3 Flatpak applications also need the theme itself:

```sh
flatpak install org.gtk.Gtk3theme.adw-gtk3 org.gtk.Gtk3theme.adw-gtk3-dark
```

## After a GNOME upgrade

The Shell theme is generated from the stylesheets of one GNOME Shell release. After upgrading GNOME, run `./gattuccino apply` again to rebuild it for the new one.

If your distribution's version has no upstream release of the same name, set the closest one, for example `./gattuccino configure --shell-version 49.2`.

## Limits

- The login screen is not themed. The lock screen keeps GNOME's look too, with one exception: with `blur` and `blur-background` on, the blur extension also runs while the screen is locked, and gives the lock screen's blurred background (the clock and the password prompt share it) the wallpaper picture in place of the Shell's own, which has been seen to come up black, blurred by `blur-background-radius`. Its dimming stays GNOME's. With `accent-selection` on, the password field also takes the accent (see the dock above for how).
- Buttons and cards inside translucent popups stay solid, so that they remain readable. Notification banners, on-screen displays, the window switcher and dialogs are not translucent.
- GTK 3 applications only follow with the adw-gtk3 theme. Qt, Electron and Firefox do not use these colors at all.
- With `accent-selection` on, GTK 3 applications get the accent on menu items and on hovered sidebar rows, but not on the selected row: GTK 3 stylesheets cannot match one.
- Applications that set colors of their own keep them.

## How it works

Nothing here is a stylesheet written from scratch. The Shell theme is GNOME Shell's own stylesheet, downloaded for your version and recompiled with the Catppuccin palette in place of Adwaita's, plus a few targeted edits for the accent and the optional effects. Each edit checks that the line it changes is there, so an unsupported GNOME Shell release fails with a message instead of producing a half-themed desktop.

The application colors are not a GTK theme either: they set the color variables that libadwaita exposes for recoloring, and the named colors adw-gtk3 shares with it.

```
gattuccino                  the command
src/gattuccino/              the package it imports (in src/: it shares its name with the command)
  palette.py                the four flavors, and how GNOME's accents map to Catppuccin's
  preferences.py            the preferences and their checks
  sources.py                downloads the GNOME Shell stylesheets
  shell_theme.py            builds the Shell theme
  gtk_theme.py              generates the application colors
  desktop.py                paths, gsettings, extensions, Flatpak
  install.py                apply and uninstall
extensions/                 the three extensions
tests/                      tests
```

## Tests

```sh
python3 -m unittest discover -s tests -t .
```

The tests run the real command in a throwaway home folder, with stand-ins for `gsettings`, `gnome-extensions`, `glib-compile-schemas`, `flatpak` and `gnome-shell`, so they change nothing on the machine. The window is built with GTK and changed as a person would, but never shown; those tests are skipped if GTK 4 or a display is not there. The extensions are tested with [Node.js](https://nodejs.org) against stand-ins for GNOME Shell's objects; those tests are skipped if it is not installed. The first run downloads the GNOME Shell stylesheets into `tests/.cache`.

## Credits and license

- Based on [gnome-catppuccin](https://github.com/elisesouche/gnome-catppuccin) by Élise Souche, which had the idea of recompiling GNOME Shell's stylesheet with the Catppuccin palette.
- The palette is [Catppuccin](https://github.com/catppuccin/palette)'s.
- The generated Shell theme is derived from [GNOME Shell](https://gitlab.gnome.org/GNOME/gnome-shell)'s stylesheets, which are licensed under the GPL, version 2 or later. They are downloaded when the theme is built and are not part of this repository.

This project is under the MIT license: see [LICENSE](LICENSE).
