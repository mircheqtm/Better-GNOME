# Next design directions

These are **AI-generated design concepts**, not verification screenshots. Network names and folder content are generic. The selected directions below are now implemented in CSS; the concepts are retained to explain the choice.

## Quick Settings

![Two Quick Settings directions](images/quick-settings-proposals.png)

1. **Quiet tiles**: lower visual weight, compact shapes, accent icons with restrained fill. Best incremental fit with current behavior.
2. **Compact list**: flat rows and small accent markers. Cleaner but may require a more involved Shell layout change.

Selected: **Quiet tiles**, with transparent top action buttons and a border only on hover or keyboard focus. Border width is reserved in all states to avoid movement. Applied in `src/quick-settings.css`; [actual Shell capture](images/quick-settings-actual.png) is now available.

## Files

![Two Files directions](images/files-proposals.png)

1. **Comfortable sidebar**: neutral selected card, 32 px minimum rows, clear category spacing. Closest to the current theme.
2. **Quiet navigation**: a narrow accent marker, minimal fill, more whitespace. Requires careful selection/focus distinction.

Selected: **Quiet navigation**. Applied through shared GTK3/GTK4 navigation selectors, with a 2 px accent marker and comfortable row sizing. [Before](images/sidebar-before-marker.png) / [after](images/sidebar-gtk4.png).
