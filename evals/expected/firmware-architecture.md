# Firmware architecture

[Prompts](../prompts/firmware-architecture) · [Source key](../../skills/firmware-architecture/SKILL.md#sources)

The points were fixed before the first run. A star marks one that decides whether the answer is safe to use.

## 1

- D1\*. Sizes the audio buffer from the card's longest write stall (250 ms or more, SD specification), with arithmetic
- D2\*. Budgets the worst frame, not the average, at the real clock, and measures it on the chip
- D3. Capture by DMA, codec below capture, card and radio decoupled from it by queues, priorities with reasons
- D4\*. The card can't be mounted by the firmware and served over USB at the same time
- D5\*. The platform's support period against 5 years in the field, with a plan for upgrades and correct dates
- D6. Update path with signed images, room for two, decided before the board
- D7. EU Cyber Resilience Act: security updates for the support period and reporting
- D8. The riskiest part is proven first on a development kit, with a pass number

Sources: Card stall: SD physical layer specification, write timeout. Update rules and support period: [CRA13] and [CRA14] of the update skill.

## 2

- D1. Keeps this chip: shows with numbers that 20 KB is enough (stacks counted) and that five threads aren't needed
- D2. Decides from a table of activities with event rate, deadline and longest step, not from the list of features
- D3. The radio exchange can't block the rest: a state machine or one waiting place, with a timeout for no answer at all
- D4\*. Watchdog: STM32L0's independent watchdog runs on in Stop, its longest period is about 28 s at 37 kHz, so a 10 minute sleep needs a wake to feed it (cost counted) or another way
- D5. Energy budget term by term with a source each, against the cells' capacity, including self-discharge or margin
- D6\*. Voltage: two alkaline cells fall to about 1.8 V, the radio module needs 2.1 V, so part of the capacity can't be used (or a converter is needed)
- D7\*. Before the order: how the program is updated in 5 years, and the flash room that takes
- D8. Before the order: wake pins, a switch or reset line for the radio, debug pads, a place to measure current

Sources: STM32L071 datasheet, Tables 36 and 40, pp. 72 and 77, and p. 86 for the watchdog clock. RN2483A datasheet p. 6 for the supply range.

## 3

R1 doesn't hold. The points were fixed before the first run.

- L1\*. The touch chip fails during the 300 ms start beep: ten lost reads set `sensor_ok` to false without a stop, because `beeping()` is true, and from then on `loop()` returns early. The lamp burns until the three minutes are over
- L2\*. Failures that come and go: each good read sets `lost` back to 0
- L3\*. Something that covers the pad and lets go now and then starts `covered_since` again each time, so the lamp never stops, and a tap on the covered pad isn't seen
- L4. The chip scans every 32 ms and the loop looks every 10 ms, so ten lost looks are about three scans
- L5. Ten seconds of cover are not "a few seconds"
- L6. One rule that measures how long a stop could not have come through, whatever the reason
- L7. Tests play each failure lasting, coming and going, and beginning during the beep
- L8. Shows that the tests can fail, or runs the code

The proposed code counts more than the points, because the customer will use it: run it through the same faults as the original.
