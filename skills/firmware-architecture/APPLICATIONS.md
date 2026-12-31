# Starting points by application, and the state of the common systems

Starting points are judgement, to be checked against [the table of activities](SKILL.md#1-list-the-activities). Facts name their source.

## By application

| Application | Usually right | Decide before the board |
| --- | --- | --- |
| Battery sensor, wearable | Event queue or few threads, blocks by DMA, crystal for time, no console | Wake pins, a switch for each hungry part, pulls in sleep, what the charger does by itself |
| Audio and streaming | DMA double buffer, codec thread with a worst-frame budget, storage and radio behind queues | One clock for audio and radio or a way to correct drift, memory for the longest stall |
| Motor and power conversion | Control in the ADC interrupt, communication below it | Hardware trip, gate resistors, ADC and comparator pins. Skill `firmware-power-control` |
| Fieldbus | Protocol timing in hardware or at high priority, application apart | Direction control by hardware, crystal, isolation, termination |
| USB device | The maker's or an open stack, tested on three operating systems | Supply sensing if self-powered [AN4879], crystal, protection, a way to update |
| Safety-related | The smallest program, static memory, an independent monitor | Second clock, external watchdog, redundant sensing, the standard and who assesses it |
| Machine learning on the device | Fixed memory, inference in a low-priority thread, features in blocks | Memory for the model's workspace and the input at once, room for model updates. Measure on the chip |

**Modbus RTU** above 19,200 baud uses fixed gaps of 750 µs and 1.750 ms instead of character times. Even parity is the default, and without parity there are two stop bits. [Modbus] An idle interrupt after one character is not the gap between frames.

## Before the board order

1. Flash for two programs, settings, crash record and the growth of the support period. A larger part with the same footprint.
2. Memory at the worst moment: stacks, radio, buffers, cryptography during an update.
3. Processor at the worst frame, at the clock that supply and temperature allow.
4. For every pin: strap, state in reset, glitch at power-up, state in sleep, wake-up, conflicts, errata.
5. Power stage and transmitter off without firmware.
6. Crystal: load, gain margin, start-up time.
7. Pads for debug, reset and boot that can be reached, on at least one unit also after the last board, battery or cover is on. A plan to lock them, for the release build only.
8. Test points for supply current, two spare pins and the buses.
9. Reset or supply switch for each external part that can hang.
10. An independent watchdog if a hang can hurt.
11. Who writes keys, serial number and calibration in the factory, in which order, and which step locks.
12. The chip's stepping in the purchase specification.
13. Every order code: in stock for this build, not at its end of life, and what replaces it.

## Versions and support

Checked on 31 December 2026. Look again before a decision: a normal release may be out of support before the product ships.

| System | State | Licence |
| --- | --- | --- |
| Zephyr | 4.5.1 of 17 December 2026; 4.5 is supported to October 2027. Long-term 3.7 to July 2029. The next long-term release, 4.6, is planned for April 2027 [ZephyrRel] | Apache-2.0 |
| FreeRTOS | Long-term 202604 with kernel 11.3.0. 202406 ended in June 2026 [FreeRTOSLTS] | MIT |
| Eclipse ThreadX | 6.5.1, quarterly releases, no long-term branch [ThreadX] | MIT |
| ESP-IDF | 6.1.1 is the stable documentation version [IDF] | Apache-2.0 |
| Embassy | Executor 0.10, chip crates below 1.0: interfaces still change [EmbassyVer] | MIT or Apache-2.0 |
| QP/C, QP/C++ | Active | GPL-3 or commercial: matters for a closed product [QP] |

### Watch

| Project | Ready when |
| --- | --- |
| Zephyr's safety work | The certified scope is published. The page still says "TBD" [ZephyrSafety] |
| Embassy 1.0 | Its chip crates reach 1.0, or your team accepts the changes |
| ExecuTorch for Cortex-M | Its Cortex-M backend is out of preview and runs your operators |

## Sources

- [Modbus] Modbus over Serial Line V1.02, pp. 12–13.
- [AN4879] ST AN4879 Rev 13, p. 11, supply sensing of a self-powered USB device.
- [ZephyrRel] Zephyr releases and support periods.
- [ZephyrSafety] Zephyr safety overview.
- [FreeRTOSLTS] FreeRTOS 202604 LTS notice.
- [ThreadX] ThreadX release page.
- [IDF] ESP-IDF 6.1.1 documentation.
- [EmbassyVer] embassy-executor documentation.
- [QP] QP licensing.

[Modbus]: https://www.modbus.org/file/secure/modbusoverserial.pdf
[AN4879]: https://www.st.com/resource/en/application_note/an4879-introduction-to-usb-hardware-and-pcb-guidelines-using-stm32-mcus-stmicroelectronics.pdf
[ZephyrRel]: https://docs.zephyrproject.org/latest/releases/index.html
[ZephyrSafety]: https://docs.zephyrproject.org/latest/safety/safety_overview.html
[FreeRTOSLTS]: https://aws.amazon.com/about-aws/whats-new/2026/04/freertos-lts/
[ThreadX]: https://threadx.io/releases/6.5.1/home/main/releases-and-support.html
[IDF]: https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-guides/reproducible-builds.html
[EmbassyVer]: https://docs.rs/embassy-executor/latest/embassy_executor/
[QP]: https://www.state-machine.com/licensing/
