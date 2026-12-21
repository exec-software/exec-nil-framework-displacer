# Scrolling and keyboard focus

Use a `Viewport` to scroll a column of controls. The panel bounds are in
logical canvas units. Lay out the items once relative to the top left of
the content, starting at (0, 0). A positive offset moves the rows up.

## Set up the list

Keep the panel and focus index across frames. This example has three
56-unit rows in a panel that displays two rows at a time.

```matrix
value panel is make-viewport with (make-box with 24.0, 64.0, 320.0, 112.0), 168.0
value stops as array of boolean is [yes, no, yes]
variable focused as number is -1
```

Pass a distance in logical units to `scroll-by`. For a drag, subtract the
current pointer y from its previous y. For a wheel, multiply the signed
line count by your preferred line height. Suppress the click when a drag
starts scrolling. On resize or content changes, call `resize-viewport with
panel, bounds, content-height`. Both operations clamp the offset between
zero and `viewport-limit with panel`.

## Move focus

On Tab, pass the current Shift state as the last argument. When processing
ordered input, use the modifier state at the Tab event. This example uses
the simpler per-frame key queries.

```matrix
when was-key-pressed with game, "tab" then
    set focused to next-focus with stops, focused, (is-key-down with game, "shift")
    when focused is at least 0 then
        value top is (focused becomes override double) times 56.0
        evaluate reveal-box with panel, (make-box with 0.0, top, 312.0, 56.0)
    end when
end when
```

`next-focus` skips disabled entries and wraps. An invalid starting index
selects the first enabled entry when moving forward and the last when
moving backward. An empty or fully disabled group returns `-1`.
`reveal-box` scrolls just far enough to show the new target. A target
taller than the panel aligns to the top. Reveal on changes of focus so
ordinary scrolling can still move the focused row offscreen.

## Draw and hit test

The geometry and focus helpers work on the package's pinned SDK.
The following drawing example uses the newer
[canvas clipping API](https://github.com/exec-software/exec-nil-framework/blob/0abfa4e766890467641964438fbe889e67f064a1/docs/standard-library/game.md).
Call it during an open frame with the drawing and pointer coordinates
in the same space.

```matrix
value clip is viewport-clip with panel
evaluate push-clip with game, clip.x, clip.y, clip.width, clip.height
variable index as number is 0
repeat while index is less than (the length of stops)
    value top is (index becomes override double) times 56.0
    value item is make-box with 0.0, top, 312.0, 56.0
    when viewport-visible with panel, item then
        value box is viewport-box with panel, item
        value control is make-checkbox with box, (formatted "Option {index}"), no, (focused equals index), (stops at index)
        evaluate draw-checkbox with game, control, theme
    end when
    set index to index plus 1
end repeat
evaluate pop-clip with game
value thumb is scroll-thumb with panel, 4.0, 16.0
when thumb.height is greater than 0.0 then
    evaluate draw-rectangle with game, thumb.x, thumb.y, thumb.width, thumb.height, theme.muted
end when
```

`viewport-box` maps the entire row to the canvas. Clipping it during
drawing keeps partially visible controls at their normal size.
Use `viewport-hit with panel, item, x, y` on both press and release,
passing the original content box and the logical pointer position.
Only points inside both the item and the visible content count. Right
and bottom edges are exclusive. The scrollbar indicator uses the
panel's right edge and has zero size when the content fits.
