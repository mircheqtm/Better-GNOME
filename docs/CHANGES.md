# Change catalogue

Images below are real widget renders or actual Settings captures, not proof that every app inherits the theme. Historic comparison pairs were not captured consistently during prototyping; they must not be invented. New visual PRs require matched before/after pairs.

| Area | Change | Evidence |
|---|---|---|
| Window headers | Opaque neutral surface, smaller spacing, rounded outer corners | [GTK3](images/gtk3-normal.png) |
| Window controls | No permanent background; round hover; stable coordinates | [Normal](images/buttons-normal.png), [hover](images/buttons-hover.png) |
| Header actions | Compact text/icon actions with room above and below | [Action dialog](images/header-actions-check.png) |
| Header subtitles | Hide the secondary line only in window headers | [Title-only](images/title-without-subtitle.png) |
| Popovers | Transparent outside the rounded content; no rectangular backing | [Popover](images/popover-check.png) |
| Sidebars | Quiet navigation: thin accent marker, minimal fill, comfortable rows | [Before](images/sidebar-before-marker.png), [after](images/sidebar-gtk4.png) |
| Files | Restore a shared 32 px minimum sidebar-row height after the Files regression | [Before](images/files-actual.png), [after](images/files-navigation-after.png) |
| Switches/sliders/dropdowns | Strict compact set, circular slider handle, quieter dropdown | [Controls](images/strict-gtk4.png) |
| Settings groups | No outer cards; subtle 1 px separators between rows | [Controls](images/strict-gtk4.png) |
| Accent propagation | Legacy GTK colors, modern GTK variables, Shell/BMS bridge and Settings illustration masks | [Multitasking](images/multitasking.png) |
| Accent picker | Curated presets, RGB/HEX, local preview, explicit OK; previous/system restore | [Picker](images/accent-picker.png) |
| Quick Settings | One surface around each menu toggle (shared outer border, transparent inner controls); top actions transparent with hover/focus outline | [Actual Quick Settings](images/quick-settings-actual.png) |
| Top panel | Hide Activities/status clutter, keep clock/layout/battery, add charging bolt | [Actual panel](images/panel-actual.png) |
| Layout flags | 25+ explicit layout/engine mappings; safe text fallback | [Actual layout flag](images/panel-actual.png), [mappings](FLAGS.md) |
| Dock | Transparent background, original position/autohide behavior preserved | [Actual dock in Overview](images/overview-actual.png) |
| Overview | Wallpaper blur rather than flat gray | [Actual Overview](images/overview-actual.png); requires Blur my Shell |
| Notifications | Compact calendar/message layout; no empty extra sections | [Actual calendar/media panel](images/notifications-actual.png); wider state testing remains |
| Control panel | Feature toggles, opacity/radius tokens, access to accent picker | [Control panel](images/control-panel.png) |

## Decisions and rejected approaches

- A full macOS transformation was tried and rejected. Keep Ubuntu icons and identity.
- Opaque headers were preferred over transparent ones.
- Permanent filled window-control circles were removed; hover must not shift buttons.
- Filled settings cards and outlined groups were both explored. The current direction is flat groups with hairline separators.
- A custom width patch for Settings was removed: do not fork a single app's layout as a universal solution.
- Custom accents are one explicit exception: an optional Settings integration is needed for native illustration masks and the entry point to the picker.
- Native system accents are an enum. Arbitrary RGB values live in mirc's own state; do not write hex strings into that enum.
- Blur is provided by Blur my Shell. Layering/priority is handled by a separate generated extension stylesheet.

## Not part of the theme

The machine-specific laptop brightness/GRUB repair, application installation, disk cleanup, and personal workflow setup are deliberately excluded.

## Settings comparison supplied by the maintainer

[Before](images/settings-before.jpg) / [After](images/settings-after.jpg). These actual reference images show the same Settings page, with differing dimensions, scroll positions and setting values.

## Matched standard-widget reference

These are matching synthetic GTK/libadwaita widget windows, not a recording of the user’s desktop. Baseline uses a clean default style; after uses mirc.

![Default widget reference](images/showcase-before.png)
![mirc widget reference](images/showcase-after.png)
