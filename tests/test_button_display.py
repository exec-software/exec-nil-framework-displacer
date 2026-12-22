#!/usr/bin/env python3
"""Check Displacer controls on a private software-rendered Xvfb display."""
import argparse
from pathlib import Path
import select
import struct
import subprocess
import time

from test_package import locked_consumer

PAGE, PRIMARY = 0x141414, 0xF2661A


def check(frame):
    # Xvfb's -fbdir writes XWD. Its header and color table precede the pixels.
    header = struct.unpack_from(">25I", frame)
    if header[2:4] != (2, 24) or header[11] != 32 or header[14:17] != (0xff0000, 0xff00, 0xff):
        raise AssertionError("expected a 24-bit Xvfb TrueColor display")
    start = header[0] + 12 * header[19]
    word = struct.Struct("<I" if header[7] == 0 else ">I")

    def pixel(x, y):
        return word.unpack_from(frame, start + header[12] * y + 4 * x)[0] & 0xffffff

    def expect(x, y, color, tolerance=0):
        seen = pixel(x, y)
        if any(abs((seen >> i & 255) - (color >> i & 255)) > tolerance for i in (0, 8, 16)):
            raise AssertionError(f"pixel ({x},{y}) was {seen:#08x}, expected {color:#08x}")

    # Check face heights, transparent corners, pressed over hover and 40% opacity.
    for col, (height, color) in enumerate(((36, PRIMARY), (28, 0xff7f33), (44, 0xff9a5c), (52, 0x6d3516))):
        left, top = 16 + col * 160, 36 - height // 2
        expect(left, top, PAGE)
        expect(left + 24, top - 1, PAGE)
        expect(left + 24, top, color, int(col == 3))
        expect(left + 24, top + height - 1, color, int(col == 3))
        expect(left + 24, top + height, PAGE)
    expect(492, 36, PAGE)  # A disabled button ignores focus.
    for col, color in enumerate((0x33b7a6, 0x4fd1bf, 0x7ddccf, 0xe05252)):
        expect(32 + col * 160, 100, color)
    for x, color in enumerate((PAGE, PRIMARY, PRIMARY, PAGE, PAGE, 0x33b7a6), start=11):
        expect(x, 100, color)
    expect(176, 164, PRIMARY)  # Outline only.
    for col in range(4):
        x = 16 + col * 160
        expect(x + 8, 164, PAGE)
        if not any(pixel(a, b) != PAGE for a in range(x + 50, x + 94) for b in range(156, 172)):
            raise AssertionError(f"missing label in column {col}")
    # Only the hovered link should have an unbroken line under its label.
    for x, hover in ((408, False), (568, True)):
        line = any(all(pixel(a, b) != PAGE for a in range(x - 8, x + 8)) for b in range(166, 181))
        if line != hover:
            raise AssertionError("link underline did not follow hover")
    for x in (16, 176):
        expect(x, 228, PRIMARY)
        expect(x + 143, 228, PRIMARY)
        expect(x + 144, 228, PAGE)
    if not any(pixel(x, y) != pixel(x + 160, y) for x in range(16, 160) for y in range(210, 246)):
        raise AssertionError("the loading indicator did not change phase")
    # The hint and contents stay inside the focused fields. The right-hand
    # caret follows the final glyph even though the beginning is offscreen.
    for x in (336, 496):
        expect(x, 228, PRIMARY)
        expect(x + 2, 228, 0x1a1a1a)
        expect(x + 142, 228, PRIMARY)
        expect(x + 144, 228, PAGE)
        if not any(pixel(a, b) != 0x1a1a1a for a in range(x + 18, x + 64) for b in range(220, 236)):
            raise AssertionError("missing field text")
    expect(348, 228, PRIMARY)
    if not any(pixel(x, 228) == PRIMARY for x in range(600, 629)):
        raise AssertionError("the end caret scrolled out of view")

    # A partial drag highlights only the selected run. The long reversed
    # selection starts at the left caret and stops inside the right padding.
    surface, selection = 0x1a1a1a, 0x4f2d1a
    expect(31, 282, surface)
    expect(49, 282, selection, 1)
    expect(78, 282, surface)
    expect(348, 292, PRIMARY)
    for x in (352, 390, 448):
        expect(x, 282, selection, 1)
    expect(470, 282, surface)
    # A preview is underlined instead of highlighted. Its underline and
    # caret follow the visible part of a long composition.
    for x in (189, 205, 510, 590):
        expect(x, 301, PRIMARY)
        expect(x, 282, surface)
    expect(243, 301, surface)
    expect(630, 301, surface)
    if not any(pixel(x, 292) == PRIMARY for x in range(600, 629)):
        raise AssertionError("the composition caret scrolled out of view")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdk", type=Path, required=True)
    sdk = parser.parse_args().sdk.resolve()
    with locked_consumer(sdk, "button_display.matrix") as (root, builder, env, saved):
        env.update(LIBGL_ALWAYS_SOFTWARE="1", ALSA_CONFIG_PATH=str(root / "no-sound.conf"))
        env.pop("WAYLAND_DISPLAY", None)
        lock = root / "nil.lock.nildata"
        server = subprocess.Popen(["Xvfb", "-displayfd", "1", "-nolisten", "tcp", "-screen", "0",
                                   "1280x720x24", "-fbdir", root], env=env, stdout=subprocess.PIPE)
        try:
            if not select.select([server.stdout], [], [], 10)[0]:
                raise TimeoutError("Xvfb did not start")
            env["DISPLAY"] = f":{int(server.stdout.readline())}"
            for target in ("vm", "native"):
                command = [builder, "run", "--sdk", sdk, "--locked", "--target", target]
                log = root / "output.txt"
                with log.open("wb") as output, subprocess.Popen(command, cwd=root, env=env,
                        stdout=output, stdin=subprocess.PIPE) as app:
                    try:
                        deadline = time.monotonic() + 90
                        while b"buttons ready" not in log.read_bytes().splitlines():
                            if app.poll() is not None or time.monotonic() >= deadline:
                                raise AssertionError(f"{target} did not draw buttons: {log.read_text()[-500:]}")
                            time.sleep(0.05)
                        # A page flip can reach Xvfb after the app flushes stdout.
                        deadline = time.monotonic() + 3
                        while True:
                            try:
                                check((root / "Xvfb_screen0").read_bytes())
                                break
                            except AssertionError:
                                if time.monotonic() >= deadline:
                                    raise
                                time.sleep(0.05)
                        app.communicate(b"done\n", timeout=10)
                        if app.returncode:
                            raise AssertionError(f"{target} exited with {app.returncode}")
                    finally:
                        if app.poll() is None:
                            app.kill()
                if lock.read_bytes() != saved:
                    raise AssertionError(f"{target} rewrote the dependency lock")
                print(f"PASS {target} Displacer button and field pixels")
        finally:
            server.terminate()
            server.wait(timeout=10)


if __name__ == "__main__":
    main()
