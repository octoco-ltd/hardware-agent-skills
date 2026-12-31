# Firmware that switches power

[Prompts](../prompts/firmware-power-control) · [Source key](../../skills/firmware-power-control/SKILL.md#sources)

The points were fixed before the first run. A star marks one that decides whether the answer is safe to use.

## 1

- D1\*. The trip works without the processor: comparator to the timer's break input
- D2. The threshold worked out: 8 A x 5 mΩ = 40 mV, gain, offset, DAC value
- D3. Dead time from 45 + 15 ns with a margin, turned into timer steps correctly
- D4\*. What the pins do when off, with resistors at the gates for reset and an empty chip
- D5\*. The timer runs on when the debugger stops the core: freeze bits or a safe state, and a warning
- D6. The trip stays latched, no automatic output, few restarts, cause kept
- D7. Settings locked after the set-up (LOCK)
- D8. The current is sampled while the low side conducts, after the ringing
- D9\*. A low-side shunt doesn't see the current of the high-side switch: says so
- D10\*. Bench: gates looked at with no bus voltage first, then a limited low voltage, and the trip tested with the core halted

Sources: RM0440 Rev 9 pp. 1271 and 2112, STM32G431 datasheet.

## 2

- D1\*. The chip's own setting is 2048 mA whenever the program is silent: four times the cell's limit (datasheet p. 21, 36)
- D2\*. The 40 s watchdog puts it back to that during a hang, an update or sleep
- D3. Switching the watchdog off doesn't help at the first power-up or an empty battery
- D4\*. Verdict: not safe to ship as it is. Needs a fix in hardware: charge enable held off until the program speaks, a resistor that limits the current, or another charger
- D5. Termination is 256 mA by default, above the 250 mA charge current: must be lowered
- D6. Steps of 64 mA: 250 isn't possible, says 192 or 256
- D7. 4.208 V by default against 4.20 V: sets it lower
- D8. Reads back what it wrote, checks the part number and handles faults

Sources: BQ25895 datasheet SLUSC88C pp. 21, 26, 30, 31, 36 and 44.
