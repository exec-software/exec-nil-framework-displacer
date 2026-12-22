# Single-line text field

`TextField` stores an editable UTF-8 line, a placeholder and a caret. The
application chooses which field has focus and forwards committed text from
the platform keyboard. The field itself depends only on the package's
pinned SDK.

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

Pass committed text to `field-insert`. Route editing keys to `field-key`.
Process events in arrival order. Both functions return `yes` only if the
field's content changed. A movement key can still require a redraw.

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
| `left`, `right` | Move by one Unicode scalar |
| `home`, `end` | Move to the beginning or end |
| `backspace`, `delete` | Remove the preceding or following scalar |

The host handles Enter, Tab, focus changes and keyboard visibility. Unfocused
or disabled fields ignore edits. The host can read `content` and `caret`
after each event. Both `caret` and the internal visible start `first` are
zero-based byte offsets. Movement respects UTF-8 boundaries. A combined
character such as a letter followed by a combining mark takes two steps.

## Connect the canvas

With the [ordered input SDK](https://github.com/exec-software/exec-nil-framework/blob/fc01e2743297905041c870a66b201cac96ddfdf1/docs/standard-library/game.md#text-navigation-and-scrolling),
call `set-text-input with game, yes` on focus or a fresh tap, then pass
`no` when focus leaves. Route `input-event-text` to `field-insert` for
`input-text` events and to `field-key` for `input-key` events. Handle Tab
and Enter in the form itself. For Shift+Tab, pass `input-event-shift` at
the current index to `next-focus`.

## Limits

The default `limit` is 1,024 bytes. New text must fit both that configured
limit and the canvas maximum of 16,384 bytes. Lowering the limit preserves
existing text and still allows deletion. A commit containing a control
character, a line separator or malformed UTF-8 is rejected in full. This
also applies to a commit that would exceed the limit.

Selection, clipboard commands, text composition previews and screen reader
integration remain open.
