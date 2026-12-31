# Firmware simulation, without the skill

[Prompts](../prompts/firmware-simulation) · [Expected](../expected/firmware-simulation.md) · [How this was marked](../README.md#firmware-skills-31-december-2026)

These answers are whole projects of 600 to 1,600 words with code, so they aren't copied here. What follows is what the independent marker found in them, without knowing which one had the skill.

## 1

**Larger model. 8 of 10 points, two partly. Judged a little worse.**

* **Clock.** A model of the clock control, written for this, that works out every clock from the registers and records each broken limit. Stricter than the other answer's check.
* **Faults.** 24 planted on every push, each to be caught by a named test. None of them changes a gain or a calibration.
* **Partly.** No tolerance of the sensor and no offset in any test. Nobody reads the log for hardware that the simulator lacks.
* **Weak spot.** Clock, pins, timer, converter and watchdog are all its own models. It says so, but its first-day list checks no hang, no crash and no stopped crystal on the chip.
* **Good.** One page, with a list for the schematic that comes six weeks before the boards.

## 2

**Smaller model. 10 of 12 points, one partly, one missed. Judged a little worse.**

* **Verdict.** "No. Do not pot or ship boards on the strength of this report."
* **Found.** The clock was never tested, the power-cut tests were skipped although they print "ok", the key is published, the watchdog was off, the converter was perfect.
* **Alone in this.** The update method needs equal sector sizes, which this chip doesn't have throughout.
* **Missed.** Whether any of the tests can fail.
* **Risky step.** Asks the technician to stall the real pump before anybody has confirmed the hardware protection.
