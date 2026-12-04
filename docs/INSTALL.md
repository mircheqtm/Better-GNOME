# Installation and rollback

Experimental user-local installation. No sudo, system package removal, reboot or automatic logout.

Requirements: GNOME 50, Python3 with PyGObject/GTK3/GTK4/libadwaita, GJS, gnome-extensions, GLib resource tools, and a compatible installed Blur my Shell extension. Install User Themes and enable it first. The installer does not download or replace dependencies silently.

```sh
python3 tools/install.py
```

The installer backs up existing affected files and settings under the user data directory, installs the runtime and panel extension, generates CSS, creates launchers, and configures GTK imports. Sign out/in when loading new extension code. Run the control panel with `python3 ~/.local/share/mirc-theme/control.py`.

```sh
python3 tools/restore.py /absolute/path/to/backup
```

Restore touches only recorded paths/settings. It does not uninstall Blur my Shell or other dependencies. Keep backups until you have verified the restored desktop. Review the source before running; source/documentation checks and installed-dependency checks pass, but the installer has not yet been run as a clean-machine installation.

Flatpak applications may additionally require read-only access to `~/.themes/mirc` and the GTK4 configuration directory. The installer does not grant new Flatpak permissions. Review those permissions separately. The prototype control panel's Restore button resets the theme; use `tools/restore.py` for the complete recorded installation rollback.
