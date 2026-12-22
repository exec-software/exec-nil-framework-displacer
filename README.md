# nil-displacer

A shared Matrix implementation of [Displacer](https://github.com/exec-software/exec-displacer)
controls for NIL applications. Checkboxes, buttons and single-line text fields share the
[Clay palette](https://github.com/exec-software/exec-displacer/blob/master/spec/themes/clay.md)
and draw directly on the native `nil.std.game` canvas. No browser is required.

[Checkbox](docs/checkbox.md) · [Button](docs/button.md) · [Text field](docs/field.md) · [Scrolling and focus](docs/viewport.md) · [Consumer tests](tests/contract.matrix) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

[![Support us on Ko-fi](https://img.shields.io/badge/Support_us-Ko--fi-FF5E5B?logo=kofi&logoColor=white)](https://ko-fi.com/execsoftware)

## Use the package

In your application's `nil.project.nildata`, replace `COMMIT` with a reviewed
40-character commit from [the history](https://github.com/exec-software/exec-nil-framework-displacer/commits/master/).

```text
  dependencies is an array
    item is an object
      name is "nildisplacer"
      git is "https://github.com/exec-software/exec-nil-framework-displacer.git"
      commit is "COMMIT"
    end object
  end array
```

Run `nilbuild fetch` with a [package-aware SDK](https://github.com/exec-software/exec-nil-framework/blob/874621388dc3ea280c11245ae317490b0163c202/docs/tools/packages.md).
The [manifest](nil.package.nildata) brings in [nillayout](https://github.com/exec-software/exec-nil-framework-layout)
for geometry and hit testing. Commit the generated `nil.lock.nildata` with
the application. Use `nilbuild run --locked` for subsequent runs.

```matrix
read everything from nildisplacer
read everything from nillayout
read nil.std.game
```

The [checkbox guide](docs/checkbox.md) covers the frame loop, pointer
capture and theme overrides. The [button guide](docs/button.md) explains
how to choose a size, handle keyboard activation and show progress without
moving nearby controls. The caller owns state, so different panels can
have independent themes.

## Scope

The controls are experimental. The host supplies the window, focus
order and input edges. The [pinned SDK](framework-revision.txt) supports
fixed canvases with continuous drawing. A [newer development SDK](https://github.com/exec-software/exec-nil-framework/pull/54)
also supports responsive bounds, clipping, ordered pointer events and
on-demand drawing. [Daypack](https://github.com/exec-software/exec-nil-framework-mobile/blob/eef2c102063cdfcc49c468bb71bf04fc7584961e/examples/daypack/src/main.matrix)
shows how the same checkbox works in one or two columns.

Use a [viewport](docs/viewport.md) to scroll a list, keep the focused item
visible and skip disabled controls when navigating with Tab or Shift+Tab.
The [text field](docs/field.md) accepts UTF-8, selects by keyboard or drag
and underlines pending input-method text. [Framework PR #55](https://github.com/exec-software/exec-nil-framework/pull/55)
adds host keyboard requests and ordered text, wheel and key events. The host
connects clipboard commands to the [selection API](docs/field.md#selection-and-clipboard)
and forwards composition previews when its input method supplies them.
The [editing toolbar](docs/field.md#touch-toolbar) exposes the same actions
to touch users without taking keyboard focus from the field.
System accessibility and CSS parsing remain open.
Use the standard library's `nil.std.ui` when an OS widget is needed.

## License

[MIT](LICENSE) · Execute Software. The Clay palette follows the original
[Displacer license](docs/displacer-license.txt).
