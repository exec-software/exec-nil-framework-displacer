# Contributing to nildisplacer

Open a pull request against `master`. Keep the public API in Matrix. Include a
consumer regression in [tests/contract.matrix](tests/contract.matrix) for
changes to behavior. Keep generated files, private paths and credentials out
of commits. Original contributions use the [MIT license](LICENSE).

Use Git, Python 3 and the [pinned NIL SDK](framework-revision.txt) with LLVM.
Commit changes locally before running the consumer test. It fetches this
repository at HEAD with a fresh package cache, then runs a separate application
using the same lock for both the interpreter and native compiler.

```sh
python3 -B tests/test_audit_paths.py
python3 -B scripts/audit-paths.py --root .
python3 -B tests/test_package.py --sdk "$NIL_SDK"
python3 -B tests/test_button_display.py --sdk "$NIL_SDK"
```

The display test needs Linux, Xvfb and Mesa software rendering. It starts
its own X server and compares button and text field pixels in the interpreter and the
native executable. It reads only the test framebuffer.

Both the package checks and the security audit must pass. Resolve review
conversations and get an approval from someone other than the latest pusher.
New commits dismiss stale approvals. See [security reporting](SECURITY.md).
