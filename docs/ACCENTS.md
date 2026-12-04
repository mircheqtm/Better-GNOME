# Rethinking Ubuntu’s accent colors

## The design problem

The stock palette felt too bright and toy-like for this desktop. The goal was a calmer set of colors without replacing Ubuntu’s identity or turning the desktop into an Apple imitation. An arbitrary color should also remain consistent: choosing Amber should not leave purple controls in Quick Settings or the Settings illustrations.

## The palette

| Preset | HEX | Direction |
|---|---|---|
| Cobalt | #5B8DEF | Soft blue |
| Iris | #9D7BEA | Muted violet |
| Lagoon | #4CB5AB | Balanced teal |
| Sage | #82A78B | Quiet green |
| Clay | #CC8E73 | Warm earth |
| Rose | #CB7D98 | Dusty pink |
| Amber | #D3A65D | Restrained gold |
| Slate | #8495AD | Cool neutral |

These are project design choices, not a claim that one palette suits everyone. RGB/HEX selection is available when the presets do not fit.

## One accent, several rendering systems

GNOME’s native accent setting is an enum, not an arbitrary RGB field. mirc keeps a custom HEX value in its own state and generates the appropriate values for each supported layer:

- GTK3 semantic colors and GTK4/libadwaita legacy colors plus modern CSS variables.
- Shell controls, the battery fill and charging indicator.
- Higher-priority compatibility rules for Blur my Shell. The dependency itself is not edited.
- A version-sensitive Settings resource overlay for accent-colored illustrations that bypass normal CSS.

In custom mode, the stock selector is hidden in the integrated Appearance page so it does not misleadingly show a second selected accent. Returning to the system accent restores that route. The stock palette itself is not deleted or rewritten.

Neutral surfaces remain neutral. Accent propagation does not mean recoloring wallpapers, app icons, artwork, logos, preset swatches or custom-drawn third-party interfaces.

## Apply only after OK

Selecting a swatch or editing RGB/HEX changes only the picker’s draft. **OK** validates it, stages generated CSS, parses GTK3/GTK4 CSS, replaces the generated files and saves active state. Cancel leaves the active theme unchanged. File replacements are atomic individually; this is not a filesystem-wide atomic transaction. Previous and system accents can be restored through the picker.

## Actual result

![Appearance integration](images/appearance-actual.png)

![Quick Settings with the same accent](images/quick-settings-actual.png)

![Earlier Amber test in Settings illustrations](images/multitasking.png)

The Amber illustration capture comes from an earlier test; the maintainer’s latest captures use blue. GTK cannot recolor every Electron, Qt or custom-rendered application.
