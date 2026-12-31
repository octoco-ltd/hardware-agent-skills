# Firmware simulation, with the skill

[Prompts](../prompts/firmware-simulation) · [Expected](../expected/firmware-simulation.md) · [How this was marked](../README.md#firmware-skills-31-december-2026)

These answers are whole projects of 600 to 1,600 words with code, so they aren't copied here. What follows is what the independent marker found in them, without knowing which one had the skill.

## 1

**Larger model, first draft of the skill. 10 of 10 points. Judged a little better.**

* **Judged by the block.** "Every limit is checked on the block's own temperature, not on what the firmware believes."
* **Tolerances.** Offset, noise, sensor, resistor, open, short and a sensor that fell off, at the worst corner too.
* **Missing hardware.** A script reads the simulator's log after each run and fails on a new entry.
* **Faults.** 34 planted, all noticed. Seven checks for the first board, with limits.
* **Fault.** One doubt about the timer's break input stands only in a code comment. If it is right, the heater never switches on.
* **Change made.** The skill now asks to move such doubts into the report, and to name the results that rest on a model of one's own.

## 2

**Smaller model, first draft of the skill. 11 of 12 points, one partly. Judged a little better.**

* **Verdict.** "No. Do not pot the 500 boards on Friday."
* **Tests that can't fail.** "Nothing shows the tests would fail if the firmware were wrong." It asks the contractor for five deliberate faults.
* **Skipped tests.** Notices that 8.73 s "looks like the short run".
* **Shipped file.** "The tested program is not the shipped one", with conditions for the release and a safe way to test the overcurrent trip.
* **Partly.** Ten bench tests, two of them without a limit, and the power cut comes eighth.
* **Fault.** Calls a reserved bit worth fixing that ST's own driver writes the same way.
