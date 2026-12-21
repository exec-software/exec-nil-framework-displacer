# Button

A `Button` describes one text action for the current frame. The application
owns focus, pointer capture and work in progress. The control owns the
appearance and decides whether a completed gesture or key press activates it.

## One action

Import `nildisplacer`, `nillayout` and `nil.std.game` as shown in the
[package guide](../README.md#use-the-package). This example keeps the same
button width while a save is running. Call it once per frame. Start the save
only when it returns `yes`.

```matrix
save-action receives game as GameWindow, theme as DisplacerTheme, focused as boolean, saving as boolean, phase as number, released as boolean, x as override double, y as override double returns boolean begin paragraph
    value save is make-button with (make-box with 24.0, 32.0, 152.0, 48.0), "Save"
    set save.focused to focused
    set save.loading to saving
    set save.phase to phase
    value key is (was-key-pressed with game, "space") or (was-key-pressed with game, "enter")
    evaluate draw-button with game, save, theme
    give button-activated with save, x, y, released, key
end paragraph
```

Pass `released` only for a release from the pointer that originally pressed
this button. Use the release position in logical canvas units. The control
checks the position against its bounds. A release on the right or bottom
edge falls outside. Clear capture on cancellation, focus loss or a layout
change. The [checkbox guide](checkbox.md) describes the same gesture rules.

Set `hovered` and `pressed` for visual feedback. Holding a button down
does not repeat the action. A keyboard press needs focus. Simultaneous
keyboard and pointer activation returns a single boolean. Disabled and
loading buttons ignore input.

## Layout

Use `button-width with game, label, size` for the preferred width, or
supply an explicit width. `button-face with control` returns the visible
rectangle centered vertically inside the full touch target. Reserve four
logical units around the face for the two-unit focus ring and its gap.

| Size | Face height | Minimum target height | Side padding | Font | Corner radius |
| --- | ---: | ---: | ---: | ---: | ---: |
| `sm` | 28 | 44 | 12 | 12 | 6 |
| `md` | 36 | 44 | 16 | 14 | 8 |
| `lg` | 44 | 44 | 24 | 16 | 8 |
| `xl` | 52 | 52 | 32 | 18 | 12 |

Every target needs at least 44 units of width and a nonempty label.
An unsupported variant or size, an empty label or an undersized target
produces an empty face and cannot activate. Use single-line labels. In a
constrained width the label shrinks to 12 units, then falls back to
`...` if it still cannot fit.

## Appearance

The default is a medium `primary` button. Set `variant` to `accent` for a
secondary action, `danger` for a destructive action, `outline` for a border,
`ghost` for a muted label or `link` for text that underlines on hover.
The [Clay theme](../src/nildisplacer/theme.matrix) supplies colors. Disabled
controls draw at 40% opacity and suppress the focus ring.

During loading, advance `phase` by one for each spinner step. Eight steps
make a turn. The caller schedules frames while progress is visible. At a
narrow width the spinner replaces the label. The button keeps its bounds.

The [rendering fixture](../tests/button_display.matrix) shows all six
variants. This implementation of the
[Displacer button specification](https://github.com/exec-software/exec-displacer/blob/master/spec/components/button.md)
currently supports text buttons. Leading and trailing image slots, icon-only
actions and platform accessibility integration remain open.
