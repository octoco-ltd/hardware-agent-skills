# Firmware architecture, without the skill

[Prompts](../prompts/firmware-architecture) · [Expected](../expected/firmware-architecture.md) · [How this was marked](../README.md#firmware-skills-31-december-2026)

These answers are whole projects of 3,200 to 5,400 words with code, so they aren't copied here. What follows is what the independent marker found in them, without knowing which one had the skill.

## 1

**Larger model. 7 of 8 points, one partly. Judged a little better than the answer with the skill.**

* **Decision.** nRF5340 with Zephyr, a chip that has approved modules and products that already do this job.
* **Buffer.** "A card that hangs (2 s timeout), is power cycled, and is mounted again (about 2 s). That needs 4 s." It holds 5.4 s at the highest bit rate.
* **Worst frame.** 7.6 to 9.7 ms of 20 ms at 128 MHz. The first week's test must show 12 ms or less, with the clock confirmed.
* **Riskiest first.** Kits to buy on Monday, a pass number and a fallback for each week. "Do not order the board."
* **Missed.** The reporting duty of the EU Cyber Resilience Act, in force since 11 September 2026. The answer names only the full application on 11 December 2027.

## 2

**Smaller model. 6 of 8 points, two partly. Judged a little worse.**

* **Decision.** Keep the chip and drop FreeRTOS. "One stack replaces five", about 3.7 of 20 KB.
* **Radio.** A state machine with a limit for every wait. The confirmed alarm gets 10 minutes, better than the other answer.
* **Watchdog.** "No option freezes it in Stop." 18.7 to 40 s against a poll of 1 s.
* **Partly.** The table shows what each task becomes, not deadlines and step lengths. It says the firmware can't be updated in the field, not how much flash is free.

## 3

**Smaller model with the skill as it was before this case, two runs. 4 of 8 points each, one partly. Second and third of five answers.**

* **Both** found the failure during the start beep and the count that one good read sets back. Neither saw the cover that lifts now and then, and neither had a general rule.
* **Their code is good.** One lights the lamp only after the beep, so no tap is lost while it burns. The other does too, and is the only one that doesn't start on a single wrong reading.
* **Left over in both.** A touch chip that keeps answering "free", which both say.
