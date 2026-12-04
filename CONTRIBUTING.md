# Contributing

Welcome! Keep Ubuntu's identity, prefer small coherent improvements over a complete imitation of another OS.

## Required visual evidence

For **each** changed element include:
1. A **before** screenshot.
2. An **after** screenshot.
3. A whole-window view where the change affects layout.

Use identical window dimensions, scaling, application state and content. Include normal, hover, pressed, focus and inactive states when relevant. Remove personal information. State whether an image is an actual capture, a widget render, or a design mockup. Do not present mockups as verified implementation.

## Technical expectations

- Put tunable dimensions and colors in the token/configuration layer; do not scatter fixed accent colors through CSS or JS.
- Support GTK3 and GTK4 where the feature is relevant; test Shell features on the documented version.
- Never change geometry between normal and hover states.
- Keep keyboard navigation and visible focus usable.
- Color picker drafts must never modify active settings before OK.
- Do not silently change wallpaper, icons, hotkeys or unrelated extensions.
- Keep optional app integrations isolated. No per-application layout fork disguised as a universal theme.
- Document dependencies, upgrade risks, rollback, and outstanding limitations.

Maintainer approval is based on visual fit and reliable behavior. A PR is not guaranteed acceptance simply because checks pass.

Every catalogue entry must show the changed area. Existing historical documentation may use after-only captures when a reliable before image is unavailable; new visual PRs must include both. A design concept never substitutes for an implementation screenshot. Entries awaiting capture are incomplete and block a release.

## Local source checks

Run `python3 tools/check.py` before opening a PR. This checks source syntax, documentation links and excluded personal state. It does not certify appearance or installation. Include your actual visual and rollback checks in the PR.
