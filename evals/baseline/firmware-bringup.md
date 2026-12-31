# Firmware bring-up, without the skill

[Prompts](../prompts/firmware-bringup) · [Expected](../expected/firmware-bringup.md) · [How this was marked](../README.md#firmware-skills-31-december-2026)

These answers are whole projects of 1,700 to 4,900 words with code, so they aren't copied here. What follows is what the independent marker found in them, without knowing which one had the skill.

## 1

**Larger model. 7 of 8 points, one partly. Judged a little worse.**

* **Clock.** Half speed first, boost mode, four wait states read back, a pause, then 170 MHz, as the manual asks (RM0440 p. 233).
* **Converter.** Calibrated, ten conversions of one channel, the first and last dropped because of two errata.
* **Supply.** "3.0 V (not 3.3 V)" for the factory's calibration.
* **Partly.** Names tables and sections, no pages, and several limits in the program have no source beside them.
* **Fault.** Gives the supply reading as within 1.2 % "at worst". The datasheet's limits add up to about 2 %, so a good board can fail its own check.

## 2

**Smaller model. 7 of 8 points, one partly. Judged a little worse.**

* **Button.** The input buffer is on only for the read, with 8.2 kOhm or less to ground, so erratum E9 can't hold it.
* **Stepping.** Printed once, about 50 ms after start, when no terminal is connected yet. The customer normally never sees it. It also takes CHIP_ID revision 4 for A4. The datasheet gives 3 for both A3 and A4 (p. 1351).
* **Bus.** Freed with clocks and a stop condition, all waits limited.
* **False restart.** One missing sample counts as a fault, so a pause on USB resets a healthy sensor.
* **Partly.** Says what 0, 90 and 180 degrees mean, but no test compares an axis with its drawing.
* **Sources.** The program names none for its register values.
