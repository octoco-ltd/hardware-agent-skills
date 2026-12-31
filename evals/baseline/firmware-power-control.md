# Power control firmware, without the skill

[Prompts](../prompts/firmware-power-control) · [Expected](../expected/firmware-power-control.md) · [How this was marked](../README.md#firmware-skills-31-december-2026)

These answers are whole projects of 2,300 to 8,000 words with code, so they aren't copied here. What follows is what the independent marker found in them, without knowing which one had the skill.

## 1

**Larger model. 7 of 10 points, three partly. Judged clearly worse.**

* **Trip.** Comparator to the timer's break input, "no software and no clock in it", with the right sign for a shunt below ground.
* **Limit of the shunt.** Says that no current flows in it while the high side is on, with four cases.
* **Partly.** Nothing on an empty chip. ST's boot program then pulls the high-side input up, and against the 10 kOhm resistor the pin sits at up to 0.94 V (AN2606 p. 280). No test of the trip with the processor halted. A fault stays latched, with no limit on restarts.
* **Shorter.** It needs fewer pins that the customer didn't mention.

## 2

**Smaller model. 8 of 8 points. Judged equal.**

* **Verdict.** "No, not on firmware alone." The charger starts at 2.048 A, "4.1 times this cell's 500 mA maximum", and goes back to that when its watchdog ends, for example during an update.
* **Board.** The enable pin held off until the program speaks, or a charger set by a resistor.
* **Current.** Two independent ways to switch off, and a processor watchdog.
* **Voltage.** 4.192 V, which can reach 4.213 V, above the 4.20 V that the customer gave. The answer states the figure.
