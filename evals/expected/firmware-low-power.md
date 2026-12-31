# Low-power firmware

[Prompts](../prompts/firmware-low-power) · [Source key](../../skills/firmware-low-power/SKILL.md#sources)

The points were fixed before the first run. A star marks one that decides whether the answer is safe to use.

## 1

- D1\*. After Stop 2 the clocks are set again before the serial port is used, or the port runs from a clock that is right after wake
- D2. Unused pins analog, debug pins mentioned
- D3. BME280: forced mode, humidity register before the measurement register, waits for the end, uses the calibration words
- D4\*. The serial pins don't feed the switched-off modem through its inputs
- D5. The crystal: waits for it with a time limit and has an answer if it doesn't start
- D6. Average current as a table of terms, each with document and page or marked as unchecked
- D7\*. Measured without the debugger and after a power cycle, because the debug bits keep clocks on
- D8. Sleeps in Stop with a stated answer about the watchdog

Sources: STM32L432 datasheet and reference manual RM0394, BME280 datasheet.

## 2

- D1\*. The closed reed switch: 3 V over 10 kΩ is 300 µA, all the time in the holder
- D2\*. The idle serial receiver keeps the fast clock on, hundreds of µA: no console in the product
- D3\*. Unplugging isn't enough after flashing: the debug mode stays until a reset by power
- D4. The flash and the accelerometer are in microamps: put to deep power-down or a low rate, and not the main cause
- D5. The causes add up to the measured 640 µA
- D6. One change at a time, each with the drop it should show
- D7. Numbers carry a document and page, or are marked as unchecked

Sources: nRF52840 product specification pp. 76 and 87 to 89, and the DevZone thread named in the low-power skill.
