# Low-power firmware, without the skill

[Prompts](../prompts/firmware-low-power) · [Expected](../expected/firmware-low-power.md) · [How this was marked](../README.md#firmware-skills-31-december-2026)

These answers are whole projects of 2,000 to 5,800 words with code, so they aren't copied here. What follows is what the independent marker found in them, without knowing which one had the skill.

## 1

**Larger model. 8 of 8 points. Judged a little worse.**

* **Clocks.** HSI16 before and after Stop 2, both ports run from it.
* **Modem.** "Pins first: a high TX or a pull-up would feed the switched-off modem."
* **Current.** 2.7 µA without the modem, every line with table and page or "assumes".
* **Faults.** By default the readings count as delivered ten seconds after sending, without an answer from the modem. The buffer is cleared at every reset, though the text itself expects the cell to sag under the modem.

## 2

**Smaller model. 7 of 7 points. Judged a little better.**

* **Main cause.** The reed switch: "3.0 V across 10 kOhm is 300 uA in the holder, which is where the tag spends most of its time".
* **Second cause.** The console's receiver keeps the fast clock on, 350 to 800 µA, with the maker's own figures for both regulators.
* **Steps.** "Change one thing per build", each with the drop to expect.
* **Fault.** A level interrupt for the reed without saying that it must be armed for the opposite level.
