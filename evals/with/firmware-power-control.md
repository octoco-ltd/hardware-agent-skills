# Power control firmware, with the skill

[Prompts](../prompts/firmware-power-control) · [Expected](../expected/firmware-power-control.md) · [How this was marked](../README.md#firmware-skills-31-december-2026)

These answers are whole projects of 2,300 to 8,000 words with code, so they aren't copied here. What follows is what the independent marker found in them, without knowing which one had the skill.

## 1

**Larger model, second draft of the skill. 10 of 10 points. Judged clearly better.**

* **States.** A table of who holds the gates in each state, and a stronger resistor on the high-side input because the boot program pulls it up.
* **Halted processor.** Stops the timer in a halt, notices the gap afterwards and stays off. One bench step halts the core and forces the trip.
* **Restarts.** Three, after a second each, then locked, with the cause kept through a reset.
* **Default.** The build that comes first refuses to run with voltage on the input.
* **Faults.** It needs an enable pin and three dividers that the customer didn't mention. A load jump from 2 to 5 A trips it, which the answer says itself. Twice as long to read.

## 2

**Smaller model, first draft of the skill. 8 of 8 points. Judged equal.**

* **Verdict.** "No firmware alone makes it safe", with the same circuit and the same registers.
* **Voltage.** 4.176 V, at most 4.197 V, inside the cell's limit.
* **States.** A table of what the charger does in each state, and the better plan for the bench.
* **Faults.** Reads the fault register twice and joins the results, so two different faults can look like a third. That ends on the safe side. It asks for no processor watchdog and says so.
