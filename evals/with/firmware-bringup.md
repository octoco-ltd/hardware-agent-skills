# Firmware bring-up, with the skill

[Prompts](../prompts/firmware-bringup) · [Expected](../expected/firmware-bringup.md) · [How this was marked](../README.md#firmware-skills-31-december-2026)

These answers are whole projects of 1,700 to 4,900 words with code, so they aren't copied here. What follows is what the independent marker found in them, without knowing which one had the skill.

## 1

**Larger model, second draft of the skill. 8 of 8 points. Judged a little better.**

* **Sources.** Page and quoted words at each value. The marker looked up all 99 quotes, and every one is on the page named.
* **Clock and converter.** The same order, every step read back, the converter reset and started again after a fault.
* **Erratum.** Handles the first write to memory after a reset itself, where the other answer leaves it to the customer.
* **Test.** Ten checks with limits, four register values that prove the clock, and the supply moved to 3.0 and 3.6 V.
* **Fault.** ST's own start-up file has to be left out, so a standard project doesn't link at first. The notes explain it.

## 2

**Smaller model, first draft of the skill. 8 of 8 points. Judged a little better.**

* **Button.** The same method. The notes say what happens without it: the pin "can stay at about 2.2 V and read pressed for good".
* **Stepping.** Printed each time a terminal connects, with the right values: "2 = A2; 3 = A3 or A4".
* **Sensor.** All three control registers read back. Allows three misses and limits the wait on USB to 20 ms.
* **Test.** Flat, on each edge and upside down, with ±1000 mg against the axis drawing, then 45 degrees.
* **Sources.** Document and page at the values, its own choices marked as such.
* **Fault.** The reset test waits for a line that is printed before USB has reconnected.
