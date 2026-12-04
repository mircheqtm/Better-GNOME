# Better-GNOME

**Less noise. Still Ubuntu.**

A focused appearance layer for GNOME: compact opaque headers, quieter controls, restrained navigation, wallpaper blur, and an accent color you can actually choose.

> Experimental · developed on Ubuntu 26.04.1 / GNOME 50.1 / Wayland · no stable release yet

![mirc desktop Overview](docs/images/overview-actual.png)
*Actual desktop capture supplied by the maintainer.*

[Visual tour](docs/GALLERY.md) · [Every change](docs/CHANGES.md) · [Install / restore](docs/INSTALL.md) · [Contribute](CONTRIBUTING.md) · [Known limits](docs/LIMITATIONS.md)

## Why I made this

I got tired of the stock accent colors. Ubuntu felt too toy-like to me, and the available palette never quite gave me the desktop I wanted.

A lot of alternative styles went in the other direction: copy Apple completely, right down to the icons and the identity. I wanted to keep Ubuntu recognizable and fix the specific places that annoyed me most.

So this project is deliberately selective: thinner headers, smaller controls, less visual clutter, calmer backgrounds, and consistent accents. There is still plenty to improve, but a large part of what bothered me every day is already addressed.

## What changes

| Area | Direction |
|---|---|
| Window headers | Opaque, compact, with consistent corner treatment |
| Header buttons | Quiet at rest; hover feedback without movement |
| Controls | Small switches, thin slider tracks, round handles, restrained dropdowns |
| Navigation | Comfortable rows and a thin accent marker instead of a heavy selected card |
| Settings groups | Flat surfaces with 1 px separators |
| Accent colors | Eight presets plus RGB/HEX; changes apply only after **OK** |
| Shell panel | Centered clock, layout flags, battery bar and charging bolt |
| Quick Settings | Restrained tiles, shared menu-toggle surfaces and transparent top actions |
| Overview and menus | Wallpaper blur provided by Blur my Shell |
| Dock | Transparent backing; Ubuntu Dock behavior retained |

The [change catalogue](docs/CHANGES.md) links evidence for each area and labels their provenance. No concept image is presented as implementation proof. Read [why and how accents were reworked](docs/ACCENTS.md).

The installed theme and runtime retain the internal name `mirc`; Better-GNOME is the public project name.

## Keep the identity

Ubuntu icons and familiar workflows stay. This is a collection of targeted improvements, not a full imitation of another operating system. Custom-drawn applications may not follow GTK styling.

Features are controlled through the appearance panel. Shared surfaces and dimensions live in `src/palette.json`; behavior switches live in `src/options.json`.

## Try it

Read [installation and complete rollback](docs/INSTALL.md) first. The installer is user-local and does not download dependencies. A compatible Blur my Shell and User Themes must already be installed.

```sh
git clone https://github.com/mircheqtm/Better-GNOME.git
cd Better-GNOME
python3 tools/install.py --check
python3 tools/install.py
```

**The installer has not yet passed a clean-session installation and rollback test.** Keep this as a development build until that check is complete. It never signs you out automatically.

## Contribute

You're welcome to bring your own improvements. For every visual change in a PR, attach **before and after screenshots of each changed element**, plus a whole-window view when layout is affected. I will review the result; if it fits the direction and I like it, I will merge it.

See [contribution rules](CONTRIBUTING.md) and the [PR template](.github/PULL_REQUEST_TEMPLATE.md). Missing historical before images in this prototype are labelled honestly; they are not permission to omit evidence in new PRs.

## Status and next steps

- [Validation report](docs/VALIDATION.md)
- [Release checklist](docs/ROADMAP.md)
- [Screenshot coverage](docs/SCREENSHOT-COVERAGE.md)
- [Architecture and integration boundaries](docs/ARCHITECTURE.md)
- [Layout flag mappings](docs/FLAGS.md)
- [Design concepts and selected directions](docs/DESIGN-PROPOSALS.md)

## Credits and license

- **TailyaGTK**, by kila2121 — [upstream](https://www.gnome-look.org/p/2380231), MIT. Vendored theme files retain that license; see [notice](licenses/TailyaGTK-MIT.txt).
- **Blur my Shell**, by aunetx and contributors — [upstream](https://github.com/aunetx/blur-my-shell), GPL-3.0. A separate dependency, not a blur implementation authored by this project. The compatibility bridge derives rules from its installed stylesheet; see [license](licenses/Blur-my-Shell-GPL-3.0.txt).
- Original mirc code — **GPL-3.0-or-later**, see [LICENSE](LICENSE).
- GNOME, GTK, libadwaita, Ubuntu and Yaru remain the work of their respective projects. Their icons and identity are not claimed as our own.

No personal configuration state or brightness/GRUB repair is shipped. Published as an experimental source snapshot, not a stable release.
