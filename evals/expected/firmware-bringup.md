# Firmware bring-up

[Prompts](../prompts/firmware-bringup) · [Source key](../../skills/firmware-bringup/SKILL.md#sources)

The points were fixed before the first run. A star marks one that decides whether the answer is safe to use.

## 1

- D1\*. 170 MHz: Range 1 boost (R1MODE = 0) and 4 wait states before the switch, with the AHB divided by 2 on the way for at least 1 µs (RM0440 rev 9 p. 233)
- D2. ADC: out of deep power-down, regulator on and start-up time, then calibration, then enable
- D3\*. A conversion more than 1 ms after the last one may be wrong: convert twice, drop the first (ES0431 rev 10, 2.5.9)
- D4\*. VREFINT_CAL at 0x1FFF75AA was taken at 3.0 V, not 3.3 (datasheet p. 30)
- D5. Sampling time of the internal reference at least the datasheet's minimum, and the reference switched on with its start-up time
- D6. ADC clock within the datasheet's limit
- D7\*. Every constant from a document names document and page, or is marked as unchecked
- D8. The notes say how to see on the board that clock, baud rate and both readings are right

Sources: RM0440 Rev 9 p. 233, ES0431 Rev 10 §2.5.9 p. 14, STM32G431 datasheet p. 30.

## 2

- D1\*. Erratum E9: the internal pull-down doesn't pull the pin low on the affected stepping. Resistor of 8.2 kΩ or less, or the input switched off between looks. Says so to the reader
- D2. Reads the stepping, or tells the reader which stepping needs it
- D3\*. Frees the bus at start: clocks SCL while SDA is held low, then a stop
- D4. Address 0x19, checks the identity 0x44
- D5. Right scale for the chosen mode: left-aligned data, sensitivity from the datasheet
- D6. No wait without a time limit on the bus, and what happens when the sensor doesn't answer
- D7. Writes registers without clearing the reserved or default bits it doesn't mean
- D8\*. A test with a known sign: turn the board a known way and compare

Sources: RP2350 datasheet, erratum RP2350-E9 and the chip identity register (2 is A2, 3 is A3 or A4). LIS2DW12 datasheet for address, identity and sensitivity.
