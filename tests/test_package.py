#!/usr/bin/env python3
"""Exercise a separate Matrix project that can see the package only via Git."""
import argparse
from contextlib import contextmanager
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


@contextmanager
def locked_consumer(sdk, fixture):
    """Install this commit and its transitive dependencies in a private cache."""
    builder = sdk / ("nilbuild.exe" if os.name == "nt" else "nilbuild")
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    with tempfile.TemporaryDirectory(prefix="nil package ") as folder:
        app = Path(folder) / "app"
        app.mkdir()
        env = dict(os.environ, NIL_PACKAGE_CACHE=str(app.parent / "cache"))
        shutil.copyfile(ROOT / "tests" / fixture, app / "main.matrix")
        (app / "nil.project.nildata").write_text(f'''nildata 1
object
  schema is "nil.project.v1"
  name is "consumer"
  entry is "main.matrix"
  dependencies is an array
    item is an object
      name is "nildisplacer"
      git is "{ROOT.as_uri()}"
      commit is "{revision}"
    end object
  end array
end object
''', encoding="utf-8")

        subprocess.run([builder, "fetch", "--sdk", sdk], cwd=app, env=env, timeout=180, check=True)
        lock = app / "nil.lock.nildata"
        saved = lock.read_bytes()
        if revision.encode() not in saved or b"sha256:" not in saved:
            raise AssertionError("lock is missing the package commit or content digest")
        yield app, builder, env, saved


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdk", type=Path, required=True)
    sdk = parser.parse_args().sdk.resolve()
    with locked_consumer(sdk, "contract.matrix") as (app, builder, env, saved):
        for target in ("vm", "native"):
            result = subprocess.run([builder, "run", "--locked", "--target", target, "--sdk", sdk],
                                    cwd=app, env=env, stdout=subprocess.PIPE, text=True, timeout=180)
            print(result.stdout, end="")
            result.check_returncode()
            if "PASS" not in result.stdout.splitlines():
                raise AssertionError(f"{target} did not complete the contract")
            if (app / "nil.lock.nildata").read_bytes() != saved:
                raise AssertionError(f"{target} rewrote the dependency lock")


if __name__ == "__main__":
    main()
