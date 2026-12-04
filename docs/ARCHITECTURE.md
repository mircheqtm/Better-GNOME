# Architecture

`src/palette.json` contains shared dimensions and surfaces. `src/options.json` selects features. `src/palette.py` renders GTK3, GTK4/libadwaita and Shell CSS from `palette-base` plus focused modules.

The accent picker keeps drafts in memory. OK validates a #RRGGBB value, stages CSS, parses GTK3/4 CSS, replaces generated files, then saves active state. It selects a readable foreground. Individual file replacements are atomic; the complete multi-file update is not a filesystem-wide atomic transaction.

`extension/` supplies the minimal panel, flags, battery and notification layout. `AccentStyleWatch` refreshes its generated accent stylesheet without rebuilding the panel once the new extension code has been loaded. A bounded state-aware refresh fallback supports the current prototype.

`bms_accent.py` derives compatibility rules from the installed Blur my Shell stylesheet. It does not claim ownership of the blur implementation.

The optional Settings integration overlays installed resources at launch, preserving IDs and signal names. It adds the picker entry point and adapts CcMaskPaintable illustrations that bypass CSS. It changes neither Settings width nor system binaries. This integration is version-sensitive and must be tested after updates.

Repository sources are installed under `$XDG_DATA_HOME/mirc-theme`; the current personal development checkout is separate. Do not package active personal state, backup trees, logs or unsanitized captures.

## GNOME 50 menu toggles

`QuickMenuToggle` is a `.quick-toggle-has-menu` container whose box contains a `.quick-toggle`, `.quick-toggle-separator`, and `.quick-toggle-menu-button.icon-button`. The shared background and border belong to the outer container. Children must not inherit standalone tile styling. Both child actions remain keyboard-focusable; the menu arrow remains a separate action. Source verified from the installed Shell resource `/org/gnome/shell/ui/quickSettings.js`.
