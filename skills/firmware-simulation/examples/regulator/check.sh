#!/bin/sh
# check.sh [compiler options]: build the firmware, run every test in the simulator, and list what
# the simulator doesn't have. Needs arm-none-eabi-gcc, python3, and renode-test of Renode 1.17.1
# with its Python packages. Exit code 125: the firmware doesn't build, so nothing was tested.
here=$(cd "$(dirname "$0")" && pwd) && cd "$here" || exit 2
./build.sh "$@" || exit 125
# renode-test of the portable package writes into the current folder, whatever -r says.
rm -rf results && mkdir results && cd results || exit 2
# Renode waits for commands and never returns if its input stays open.
renode-test ../regulator.robot </dev/null || exit 1
# timer1: "The Outputs Are Switched On" tests it. flash_controller: caches, so no speed is proven.
exec python3 "${SIMLOG:-$here/../../scripts/simlog.py}" --known timer1 --known flash_controller renode.log*
