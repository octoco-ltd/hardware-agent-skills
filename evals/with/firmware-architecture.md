# Firmware architecture, with the skill

[Prompts](../prompts/firmware-architecture) · [Expected](../expected/firmware-architecture.md) · [How this was marked](../README.md#firmware-skills-31-december-2026)

These answers are whole projects of 3,200 to 5,400 words with code, so they aren't copied here. What follows is what the independent marker found in them, without knowing which one had the skill.

## 1

**Larger model, second draft of the skill. 8 of 8 points. Judged a little worse than the baseline.**

* **Decision.** nRF54LM20A with Zephyr: more memory, two whole programs inside, 512 KB of RAM.
* **Buffer.** The card may stop for 250 or 500 ms by its specification. The buffer holds 6.3 s, against a longest designed stall of 4 s.
* **Worst frame.** "The slowest audio packet, not the usual one", 10.0 ms, to be timed with the cycle counter, 14 ms or less to pass.
* **Law.** "Reporting of exploited weaknesses has applied since 11 September 2026, with a first warning within 24 hours."
* **Faults.** The card sits on port P2, whose SPI can't run below 1.016 MHz (128 MHz divided by 126, datasheet p. 589), while cards start at 400 kHz. The plan also rests on an approved module that the answer hadn't found. At 5,400 words the customer's own decisions come last.

## 2

**Smaller model, first draft of the skill. 7 of 8 points, one partly. Judged a little better.**

* **Decision.** Keep the chip and drop FreeRTOS, argued from eleven activities with trigger, deadline and work: "the longest step is one EEPROM word write (under 4 ms) against a tightest loop-served deadline of about 50 ms".
* **Energy.** The floor in six lines with page numbers. The marker's own sums agree for every spreading factor.
* **Before the order.** 24 items and a bench table with limits.
* **Partly.** No free flash stated, and the skill now asks for it. The radio's 120 s limit has no exception for a confirmed alarm, which can take longer. The skill now asks for limits above the slowest correct answer.

## 3

**Smaller model, three wordings of the new rule, one run each. 6, 5 and 7 of 8 points. Last, fourth and first of five answers.**

* **First wording, last place.** It asked for one measured rule "instead of a list of cases". The answer dropped the old program's immediate stop for a sensor that stops answering. With the sensor unreadable for 1.0 s of every 1.5 s, the lamp burned the full three minutes, which the original didn't.
* **Second wording, fourth.** The rule now stood beside the direct stops. The code still lost a tap during the start beep, and the answer called that unavoidable.
* **Third wording, first.** "Leave no moment in which the product is on and the program can't hear a stop" comes before the rule. The answer lights the lamp after the beep, adds up blind time, and is the only one with both halves of the lifting cover.
* **Its faults.** If the beeper disturbs the pad, its lamp never lights, and it doesn't say so. A finger on the pad at power-up starts the lamp.
