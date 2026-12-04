# Validation report — 2026-12-04

## Passed

- `python3 tools/check.py`: Python AST parsing, JavaScript syntax with Node, local Markdown links, and absence of personal active accent state.
- `python3 tools/install.py --check`: required installed dependencies found on the development machine.
- Live palette generation: staged GTK3 and GTK4 CSS parsed before replacing active theme files.
- Maintainer supplied actual current desktop captures: panel/charging, Quick Settings, calendar/media, Overview/dock, Appearance and Files.
- Maintainer confirmed the corrected live Files appearance after its process was reopened with fresh GTK CSS.

## Not yet certified

- Clean-machine installation and complete installer rollback.
- All supported flag mappings under real keyboard engines.
- Every battery, notification, keyboard-focus, scaling and multi-monitor state.
- Compatibility with GNOME versions other than the documented development environment.

Publish as an experimental prototype. These checks do not justify a stable-release claim.
