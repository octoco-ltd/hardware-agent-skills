# Low-power firmware, with the skill

[Prompts](../prompts/firmware-low-power) · [Expected](../expected/firmware-low-power.md) · [How this was marked](../README.md#firmware-skills-31-december-2026)

These answers are whole projects of 2,000 to 5,800 words with code, so they aren't copied here. What follows is what the independent marker found in them, without knowing which one had the skill.

## 1

**Larger model, second draft of the skill. 8 of 8 points. Judged a little better.**

* **Clocks.** "No clock has to be restored after a wake-up."
* **Modem.** Transmit pin low and receive pin analogue while it is off, removed before the supply.
* **Current.** 2.80 µA without the modem, each line with document and page, typical and highest, "assumed" and "open" where unknown.
* **Measuring.** "Disconnect the probe, then switch the supply off and on ... only a power-on reset clears them."
* **Robust.** Keeps readings through a supply dip, watches the voltage and backs off.
* **Fault.** A modem that never answers "OK" is asked less and less often, down to every 8 hours, and the text doesn't put it that plainly.

## 2

**Smaller model, first draft of the skill. 7 of 7 points. Judged a little worse.**

* **Main cause.** "300 uA whenever the tag is in its holder (3.0 V / 10 kOhm). Firmware cannot stop it."
* **Second cause.** The same receiver, but estimated at 200 to 500 µA. That is too low at the top and contradicts one of its own cases.
* **Steps.** A fuller budget, a pin table, a drop for each step and a table to fill in.
* **Change made.** The skill gave no figure for the receiver. It now names 0.35 mA with the DC/DC converter and 0.8 mA without.
