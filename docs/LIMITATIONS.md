# Compatibility and outstanding work

- Verified development environment: Ubuntu 26.04.1, GNOME 50.1, Wayland, GTK3 and GTK4/libadwaita. Not a cross-distribution certification.
- GTK themes cannot control every Electron, Qt, browser or custom-drawn application.
- Actual blur requires compatible Blur my Shell and compositor support. CSS alpha alone is transparency, not blur.
- Native GTK Settings illustrations can bypass CSS; optional resource integration handles known masks.
- GNOME/GTK updates can change private structures and CSS selectors. Review and test before upgrading the supported range.
- Some switch-image baseline warnings remain in prototype GTK4 testing; investigate before a stable release.
- Theme parsing does not replace visual testing. Historic before/after documentation is incomplete and explicitly marked.
- Keyboard focus, high contrast, fractional scaling, RTL layouts, popup states and multi-monitor behavior need broader coverage.
- A flag denotes a default region/layout, not the identity of everyone who speaks a language. Mappings should become user-configurable.
- Never remove user files or silently accept a repository PR based only on screenshots.
