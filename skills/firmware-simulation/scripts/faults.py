"""Break firmware on purpose and see whether its tests notice.

Copies the project, checks that its tests pass, then applies one fault at a time, builds and runs
its test again. A fault that the tests don't notice is a hole in the tests.

    python3 faults.py faults.json

faults.json, with paths relative to the file:

    {"project": ".", "build": "make", "test": "make check", "timeout_s": 120,
     "faults": [
       {"name": "gain has the wrong sign", "file": "control.c",
        "find": "kp * error", "replace": "-kp * error"},
       {"name": "PLL never started", "build": "make CFLAGS=-DNO_PLL"}]}

A test that builds the firmware itself has to end with exit code 125 when the build fails, or a fault
that doesn't compile would look like one that was noticed. 126 and 127, a command that can't be
run, count the same.

A fault in a file may bring its own build or test. Those have to pass without the fault first, or
they would seem to notice anything. A fault that is itself nothing but a build or a test can't be
checked like that: run its command once with the fault taken out of it.

Exit code 0: every fault was noticed. 1: at least one was not. 2: the plan can't be used, for
example because the tests fail without a fault or a faulty version doesn't build. Read how each
fault was noticed: a fault that only makes the tests slow runs out of time too.
"""

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import tempfile

KEYS = {"name", "file", "find", "replace", "build", "test"}
NOT_RUN = {125, 126, 127}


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
        if not all(isinstance(value, str) for value in fault.values()):
            raise PlanError(f"{fault['name']}: everything about it has to be text")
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
        code, said = run(fault.get("test", plan["test"]), folder, seconds)
        if code in NOT_RUN:
            raise PlanError(f"{fault['name']}: the test could not run, exit code {code}\n{said}")
        return code, said


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("plan", type=Path)
    args = parser.parse_args()
    # Ended by "timeout" or a CI job, it still stops the simulator and removes its copy.
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(128 + signal.SIGTERM))
    try:
        plan = read_plan(args.plan)
        project = (args.plan.parent / plan.get("project", ".")).resolve()
        # A test that fails anyway would seem to notice every fault. Where a fault changes no file,
        # its own build or test is what's wrong with it.
        usual = {"build": plan.get("build"), "test": plan["test"]}
        ways = [usual, *({**usual, **fault} for fault in plan["faults"] if "file" in fault)]
        for build, test in dict.fromkeys((way["build"], way["test"]) for way in ways):
            code, said = attempt(plan, project, {"name": "no fault", "build": build, "test": test})
            if code != 0:
                raise PlanError(f"the tests don't pass without a fault: {test}\n{said}")
        print("passes   no fault")
        missed = slow = 0
        for fault in plan["faults"]:
            code, said = attempt(plan, project, fault)
            missed += code == 0
            slow += code is None
            how = "ran out of time" if code is None else f"exit code {code}"
            telling = [line.strip() for line in said.splitlines() if re.search(r"[^\W_]{2}", line)]
            last = telling[-1][:100] if telling else "no output"
            print(f"{'noticed' if code != 0 else 'MISSED':8} {fault['name']} ({how}: {last})", flush=True)
    except (PlanError, OSError, ValueError) as error:
        print(f"no result: {error}", file=sys.stderr)
        return 2
    late = f", {slow} of them only because the time ran out" if slow else ""
    print(f"{len(plan['faults']) - missed} of {len(plan['faults'])} faults noticed{late}")
    return 1 if missed else 0


if __name__ == "__main__":
    sys.exit(main())
