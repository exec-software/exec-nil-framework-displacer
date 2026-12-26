# nil-displacer

Draw [Displacer](https://github.com/exec-software/exec-displacer) controls
directly on a Matrix application's `nil.std.game` canvas. The package includes
checkboxes, buttons, single-line text fields, and a scrolling viewport. Each
panel can use the [Clay palette](https://github.com/exec-software/exec-displacer/blob/master/spec/themes/clay.md)
or supply its own colors.

The application owns the window, input events, focus order, and control state.
Use the same [layout box](https://github.com/exec-software/exec-nil-framework-layout)
for drawing and hit testing so a label and its control respond together.

[Support Execute Software on Ko-fi](https://ko-fi.com/execsoftware)

## Choose a control

| Guide | What to implement |
| --- | --- |
| [Checkbox](docs/checkbox.md) | Toggle a row with Space or a pointer. Cancel a tap when the pointer leaves the row before release. |
| [Button](docs/button.md) | Choose a size and variant, handle keyboard activation, and display progress without moving nearby controls. |
| [Text field](docs/field.md) | Edit UTF-8 text, select by keyboard or drag, and connect the host clipboard and input method. |
| [Viewport](docs/viewport.md) | Scroll a list, keep the focused item visible, and skip disabled items during Tab navigation. |

## Use the package

Install Git and a [NIL SDK with source package support](https://github.com/exec-software/exec-nil-framework/blob/874621388dc3ea280c11245ae317490b0163c202/docs/tools/packages.md).
Add this dependency to the project object in `nil.project.nildata`. If the
array already exists, add just the item. The [package manifest](nil.package.nildata)
also supplies `nillayout`.

```text
  dependencies is an array
    item is an object
      name is "nildisplacer"
      git is "https://github.com/exec-software/exec-nil-framework-displacer.git"
      commit is "bd2dbce59e778d9dbbdb796b53c4fb1844c36d32"
    end object
  end array
```

From the application directory, run `nilbuild fetch` and commit the generated
`nil.lock.nildata`. Use `nilbuild run --locked` for subsequent runs.

### Try a checkbox without a window

This Matrix entry point simulates a press inside an enabled row. It prints
`1` for this hit. The application decides how to
update the stored value.

```matrix
book preferences
read everything from nillayout
read everything from nildisplacer

main returns override integer begin paragraph
    value bounds is make-box with 24.0, 32.0, 360.0, 64.0
    value item is make-checkbox with bounds, "Auto save", no, yes, yes
    say checkbox-pressed with item, 48.0, 64.0, yes, no
    give 0
end paragraph
```

To draw the row, [add it to a frame loop](docs/checkbox.md#one-row-on-a-fixed-canvas).
Send each press once. The [Daypack example](https://github.com/exec-software/exec-nil-framework-mobile/blob/master/examples/daypack/src/main.matrix)
shows how to wait for a matching release and adapt from one column to two.
[Field Notes](https://github.com/exec-software/exec-nil-framework-mobile/blob/master/examples/fieldnotes/src/main.matrix)
shows selection, the touch editing toolbar, and draft recovery.

## Compatibility and tests

The control API is experimental. The [SDK used by package tests](framework-revision.txt)
supports fixed canvases with continuous drawing. Responsive layouts, clipping,
and on-demand drawing require the [extended canvas API](https://github.com/exec-software/exec-nil-framework/pull/54).
For keyboard requests, composition previews, and ordered text, key, and wheel
events, use the [input extensions](https://github.com/exec-software/exec-nil-framework/pull/55).
The host provides accessibility integration. For platform widgets, use
`nil.std.ui`. Displacer does not parse CSS.

Set `NIL_SDK` to an LLVM-enabled SDK directory and run the Python 3 tests
from this repository. The [consumer test](tests/contract.matrix) fetches the
current Git commit and exercises both the interpreter and native compiler.
The display test also needs Linux, Xvfb, and Mesa software rendering.

```sh
python3 -B tests/test_package.py --sdk "$NIL_SDK"
python3 -B tests/test_button_display.py --sdk "$NIL_SDK"
```

[Contributing](CONTRIBUTING.md) · [Contributors](contributors.md) · [Security](SECURITY.md) · [MIT license](LICENSE) · [Clay palette license](docs/displacer-license.txt)
