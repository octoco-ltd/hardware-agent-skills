"""Break firmware on purpose and see whether its tests notice.

Copies the project, checks that the tests pass, then applies one fault at a time, builds and
runs the tests again. A fault that the tests don't notice is a hole in the tests.

    python3 faults.py faults.json

faults.json, with paths relative to the file:

    {"project": ".", "build": "make", "test": "make check", "timeout_s": 120,
     "faults": [
       {"name": "gain has the wrong sign", "file": "control.c",
        "find": "kp * error", "replace": "-kp * error"},
       {"name": "PLL never started", "build": "make CFLAGS=-DNO_PLL"}]}

Exit code 0: every fault was noticed. 1: at least one was not. 2: the plan can't be used, for
example because the tests fail without a fault or a faulty version doesn't build.
"""

import argparse
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile

KEYS = {"name", "file", "find", "replace", "build", "test"}


class PlanError(Exception):
    """The plan gives no answer; the message says why."""


def run(command, folder, seconds):
    """(exit code or None if it ran out of time, the end of its output)."""
    with tempfile.TemporaryFile() as out:
        process = subprocess.Popen(
            command, shell=True, cwd=folder, stdin=subprocess.DEVNULL, stdout=out,
            stderr=subprocess.STDOUT, start_new_session=True,
        )
        try:
            code = process.wait(seconds)
        except subprocess.TimeoutExpired:
            code = None
        finally:
            # A simulator that waits for input outlives the shell that started it.
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            process.wait()
        out.seek(max(0, out.seek(0, os.SEEK_END) - 2000))
        return code, out.read().decode(errors="replace").strip()


def read_plan(path):
    plan = json.loads(path.read_text(encoding="utf-8"))
    faults = plan.get("faults")
    if not isinstance(plan.get("test"), str) or not isinstance(faults, list) or not faults:
        raise PlanError('needs "test", a command, and "faults", a list with at least one entry')
    names = [fault.get("name") for fault in faults]
    if not all(isinstance(name, str) and name for name in names) or len(set(names)) < len(names):
        raise PlanError("every fault needs a name of its own")
    for fault in faults:
        if extra := set(fault) - KEYS:
            raise PlanError(f"{fault['name']}: unknown {', '.join(sorted(extra))}")
        edits = [key in fault for key in ("file", "find", "replace")]
        if any(edits) and not all(edits):
            raise PlanError(f'{fault["name"]}: "file", "find" and "replace" belong together')
        if not any(edits) and "build" not in fault and "test" not in fault:
            raise PlanError(f"{fault['name']}: changes nothing")
    return plan


def apply(fault, folder):
    path = (folder / fault["file"]).resolve()
    if not path.is_relative_to(folder.resolve()) or not path.is_file():
        raise PlanError(f"{fault['name']}: no file {fault['file']}")
    text = path.read_text(encoding="utf-8")
    if (found := text.count(fault["find"])) != 1:
        raise PlanError(f"{fault['name']}: the text to replace occurs {found} times, not once")
    path.write_text(text.replace(fault["find"], fault["replace"]), encoding="utf-8")


def attempt(plan, project, fault):
    """How the tests end with this fault: an exit code, or None for out of time."""
    seconds = plan.get("timeout_s", 120)
    with tempfile.TemporaryDirectory(prefix="faults-") as parent:
        folder = Path(parent) / "project"
        shutil.copytree(project, folder, symlinks=True)
        if "file" in fault:
            apply(fault, folder)
        if build := fault.get("build", plan.get("build")):
            code, said = run(build, folder, seconds)
            if code != 0:
                raise PlanError(f"{fault['name']}: doesn't build\n{said}")
        return run(fault.get("test", plan["test"]), folder, seconds)


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("plan", type=Path)
    args = parser.parse_args()
    try:
        plan = read_plan(args.plan)
        project = (args.plan.parent / plan.get("project", ".")).resolve()
        code, said = attempt(plan, project, {"name": "no fault"})
        if code != 0:
            raise PlanError(f"the tests don't pass without a fault\n{said}")
        print("passes   no fault")
        missed = 0
        for fault in plan["faults"]:
            code, _ = attempt(plan, project, fault)
            missed += code == 0
            verdict = {0: "MISSED", None: "noticed"}.get(code, "noticed")
            print(f"{verdict:8} {fault['name']}{' (ran out of time)' if code is None else ''}")
    except (PlanError, OSError, ValueError) as error:
        print(f"no result: {error}", file=sys.stderr)
        return 2
    print(f"{len(plan['faults']) - missed} of {len(plan['faults'])} faults noticed")
    return 1 if missed else 0


if __name__ == "__main__":
    sys.exit(main())
