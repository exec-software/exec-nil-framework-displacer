# Checkbox

A checkbox is one Matrix control drawn on a `nil.std.game` canvas. The
application owns its value, focus, and enabled state. The package stores no
window handles or global theme. Use the same layout box for drawing and input.

## One row on a fixed canvas

Import the packages in the application source.

```matrix
read everything from nillayout
read everything from nildisplacer
read nil.std.game
```

Before the frame loop, create the palette, layout and application state.

```matrix
value theme is clay-theme with nothing
value bounds is make-box with 24.0, 32.0, 360.0, 64.0
variable autosave as boolean is yes
```

Between a successful `next-frame` and `show-frame`, pass **press edges** to
the control. Here the only row always has keyboard focus and is enabled.

```matrix
value control is make-checkbox with bounds, "Auto save", autosave, yes, yes
value tapped is was-pointer-pressed with game
value space is was-key-pressed with game, "space"
when checkbox-pressed with control, (pointer-x with game), (pointer-y with game), tapped, space then
    set autosave to not autosave
    set control.checked to autosave
end when
evaluate draw-checkbox with game, control, theme
```

The host checks frame errors through `show-frame`. For several rows, determine
focus before dispatching input. Keep only one enabled row focused and direct
keyboard presses to it. A pointer press can move focus using `hit-test` on the
row's bounds. For a transformed canvas, supply pointer coordinates in the
same coordinate system as the boxes.

## Responsive layouts and release inside a row

The [application canvas API](https://github.com/exec-software/exec-nil-framework/blob/0abfa4e766890467641964438fbe889e67f064a1/docs/standard-library/game.md)
is available in a newer development SDK. The basic example above also
works on this package's older pinned SDK.

With `open-canvas`, compute each row's bounds after `wait-frame` using
`canvas-width` and `canvas-height`. Drawing and pointer coordinates already
use the same logical units. Use `push-clip` and `pop-clip` around each row
to keep its drawing inside the panel. For a partially visible row, check
the panel bounds as well as the row bounds when accepting input.

For a click or tap that can be cancelled, process every pointer event in
order, including several events that arrive in a single frame.

1. On `pointer-press`, remember the enabled row under the pointer and the
   pointer ID. Keep this capture across frames. Ignore other fingers while
   the row is captured.
2. On `pointer-release` from the captured ID, pass the release coordinates
   and one pointer activation to `checkbox-pressed` for the original row.
   Clear capture even if the release was outside the row.
3. On `pointer-cancel`, or if the layout changes, discard the capture
   without sending an activation. Keep Space handling independent.

See [Daypack's input loop](https://github.com/exec-software/exec-nil-framework-mobile/blob/eef2c102063cdfcc49c468bb71bf04fc7584961e/examples/daypack/src/main.matrix)
and its [interaction test](https://github.com/exec-software/exec-nil-framework-mobile/blob/eef2c102063cdfcc49c468bb71bf04fc7584961e/tests/test_daypack.py).

## Behavior

- `make-checkbox` takes a `LayoutBox`, single-line text label and three booleans
  in the order `checked`, `focused`, `enabled`. The returned `Checkbox` has these
  fields plus `bounds` and `label`.
- `checkbox-pressed` takes the control, pointer x and y, and two booleans for
  pointer and Space press edges. It returns a single activation even if both
  happen at once. It leaves all state untouched. Held input must not be sent
  as a new press on every frame.
- Pressing anywhere in the row, including the label, activates it. Left and
  top edges are included. Right and bottom edges belong to the next box.
  Space activates only the focused row. A disabled row ignores both inputs,
  suppresses its focus ring and shows its check state in muted ink.
- The control responds as soon as the host passes an activation. The fixed
  example passes the press immediately. Daypack waits for a matching release.
  A scrolling container must resolve gestures before sending an activation.
  The host owns navigation and accessibility integration.
- Use rows at least 48 logical units high for normal interaction. A dimension
  below 16 hides the control and disables its input. In compact rows the mark
  scales down. Labels shrink to fit down to a height of 12 and disappear if
  there is still too little space. Allocate room for the longest localized
  label. There is no wrapping or text editing.

## Color roles

`clay-theme` returns a fresh `DisplacerTheme` with
[Displacer's Clay colors](https://github.com/exec-software/exec-displacer/blob/master/spec/themes/clay.md).
Fields are packed `0xRRGGBBAA` numbers. `page` and `accent` are available to
the host. The row uses `surface` or `selected`, `foreground` for labels,
`muted` for outlines and disabled content, `primary` for focus and the checked
fill, and `inverse` for the checkmark. Set individual fields before drawing
to supply custom colors. Keep focus and checkmark contrast visible.

```matrix
value custom is clay-theme with nothing
set custom.primary to 0x75CBFFFF
```
