# Single-line text field

`TextField` stores an editable UTF-8 line, a placeholder, a caret and
a selection. The application routes keyboard and pointer input to the
focused field. The control draws temporary input-method text separately
from the committed line. It works with the package's pinned SDK.

## Create once

Import `nillayout`, `nildisplacer` and `nil.std.game` as in the
[package guide](../README.md#use-the-package). Keep this record across
frames so the caret and horizontal scroll position survive redraws.

```matrix
value title is make-field with (make-box with 24.0, 64.0, 280.0, 44.0), "", "Title"
set title.limit to 120
```

Use single-line text for both the initial value and the placeholder. The
constructor keeps the valid prefix of each, up to 1,024 bytes. The caret
starts at the end of the initial value. A field starts enabled and unfocused.
On resize, replace `title.bounds` and retain the record.

## Route input

When a press hits an enabled field, focus it and position the caret at the
nearest visible character boundary. Give only the focused field keyboard
input. Pass the pointer's logical canvas x coordinate to `place-caret`.

```matrix
when title.enabled and (hit-test with title.bounds, x, y) then
    set title.focused to yes
    evaluate place-caret with game, title, x
end when
```

Pass committed text to `field-insert`. Route editing keys to `field-key`
and shifted movement keys to `field-extend`. Process events in arrival
order. Insertion returns `yes` for an accepted commit. Key handlers return
`yes` for a deletion. Movement and changes to the selection still need a
redraw.

```matrix
value inserted is field-insert with title, "Café"
value moved is field-key with title, "left"
value edited is field-key with title, "backspace"
evaluate draw-field with game, title, theme
```

For an initially empty, focused field these calls leave `Caé` with the
caret before `é`. Draw during an open frame. The field needs at least
44 × 28 logical units. It measures whole runs in the canvas font and
keeps the caret visible as the text scrolls. Use the caller's clip for
a partially visible field in a [scrolling panel](viewport.md).

| Key | Effect |
| --- | --- |
| `left`, `right` | Move by one Unicode scalar or collapse a selection to that side |
| `home`, `end` | Move to the beginning or end |
| `backspace`, `delete` | Remove the selection, or the preceding or following scalar |

The host handles Enter, Tab, focus changes and keyboard visibility. Unfocused
or disabled fields ignore edits. The host can read `content` and `caret`
after each event. Both `caret` and the internal visible start `first` are
zero-based byte offsets. Movement respects UTF-8 boundaries. A combined
character such as a letter followed by a combining mark takes two steps.

## Selection and clipboard

Use `field-extend` for Shift+Left, Shift+Right, Shift+Home or Shift+End.
The first movement anchors the selection. Later movements extend or
shrink it, even across the anchor. The caret marks the moving end.

```matrix
value entry is make-field with title.bounds, "Café", ""
set entry.focused to yes
evaluate field-extend with entry, "left"
value copied is field-selection with entry
value replaced is field-insert with entry, "e"
```

Here `copied` is `é` and the committed line becomes `Cafe`. A rejected
insertion leaves the entire selection available to retry. The field stores
`anchor` as a byte offset, or `-1` when the selection is empty. Query
`field-selection` to get the selected text in reading order.

For a drag, call `place-caret` once on press, capture that pointer, then
call `extend-caret with game, entry, x` on its moves and release. Dragging
outside the left or right edge reaches the start or end of a long line.
Stop extending on cancellation. A new press clears the previous selection.

The application owns the clipboard. Route commands only to an enabled,
focused field. An inactive field can retain a selection.

| Command | Host action |
| --- | --- |
| Select all | Call `field-select-all with entry`. |
| Copy | Write a nonempty `field-selection` to the clipboard. |
| Cut | Copy first. Only after a successful write, call `field-key with entry, "delete"` while the selection is still active. |
| Paste | Pass the clipboard text to `field-insert`. An empty paste leaves the selection intact. |

## Touch toolbar

The toolbar offers Select all, Cut, Copy and Paste. Supply a rectangle at
least 176 × 44 logical units so each button has a 44-unit touch target.
Allow extra width for full labels. An empty field enables only Paste.
Copy and Cut require a selection. A disabled or unfocused field disables
all actions. The toolbar never reads the clipboard to decide what to draw.

```matrix
value area is make-box with 24.0, 520.0, 320.0, 44.0
value action is edit-bar-hit with area, entry, x, y
evaluate draw-edit-bar with game, area, entry, action, theme
```

Store the nonempty action and pointer ID on press. Pass that action to
`draw-edit-bar` while pressed and an empty string at rest. On release, check
the ID and hit-test again. Run the command only if both actions match.
The names are `select-all`, `cut`, `copy` and `paste`. Clear the capture
on cancellation, focus loss or resize. Keep the field focused so the
keyboard remains available after the action.

## Composition and previews

Pass each complete input-method preview to `field-preedit with entry, preview`.
The field draws the newest preview underlined over the selection, or at
the caret when nothing is selected. The original content, selection and
scroll position survive. Autosave and copy should use committed text only.

On commit, call `field-insert` once with the final text. A commit clears
the preview even if it exceeds the field limit. On cancellation or focus
loss, call `field-preedit with entry, ""`. A valid preview can temporarily
exceed the configured commit limit while still fitting the canvas.

For a read-only label in a list, use
`field-preview-line with game, entry.content, 16.0, available-width`.
It measures the default canvas font and appends `...` to a clipped line at
a complete Unicode scalar. It returns an empty string if the line needs
clipping and the marker alone would not fit.

## Connect the canvas

With the [ordered input SDK](https://github.com/exec-software/exec-nil-framework/blob/fc01e2743297905041c870a66b201cac96ddfdf1/docs/standard-library/game.md#text-navigation-and-scrolling),
call `set-text-input with game, yes` on focus or a fresh tap, then pass
`no` when focus leaves. Route `input-event-text` to `field-insert` for
`input-text` events. Use `input-event-shift` at the current `input-key`
index to choose between `field-key` and `field-extend`. Handle Tab and
Enter in the form itself. For Shift+Tab, pass the Shift state to `next-focus`.

## Limits

The default `limit` is 1,024 bytes. New text must fit both that configured
limit and the canvas maximum of 16,384 bytes. Lowering the limit preserves
existing text and still allows deletion. A commit containing a control
character, a line separator or malformed UTF-8 is rejected in full. This
also applies to a commit that would exceed the limit.

Text movement is scalar-based. Grapheme navigation, a separate caret inside
the composition and screen reader integration remain open.
