# Watch list: simulators that may become the better choice

Last checked on 31 December 2026. Check again every three months, and when a project publishes a release.

## Entrance exam

Before a simulator, or a new version of one, moves into [the table](SIMULATORS.md#which-one), run these on it:

1. Leave out the clock setup. The tick rate must change as on the chip.
2. Read an input with nothing attached, and one with a known offset. No invented value, and the offset must reach the firmware.
3. Make a handler longer than its period. The overrun must show at the chip's real speed.
4. Use a peripheral that it lacks. It must say so.

[The regulator example](examples/regulator/faults.json) holds the first three for an STM32F405. Record the version and the result in [the table of what they got wrong](SIMULATORS.md#what-they-got-wrong), good or bad.

## Projects

| Project | Promises | Missing now | Ready when |
| --- | --- | --- | --- |
| [Renode for ESP32](https://raw.githubusercontent.com/renode/renode/master/CHANGELOG.md) | ESP32, S2 and S3 in the best open simulator | ESP-IDF start-up, a platform file in the release, Wi-Fi | A release boots an ESP-IDF example |
| [LabWired](https://github.com/w1ne/labwired-core) | One `pip install`, 178 chips, a check for unmodelled registers | A CPU clock that follows the firmware, no invented converter data | It passes the exam, and comparisons with boards are published |
| [rp2350sim](https://github.com/akhenakh/rp2350sim) | RP2350 with nearly all peripherals, without a display | Independent proof. We did not run it | It passes the exam, and others report comparisons with boards |
| [EmbedGym](https://embedgym.github.io) | Firmware, 41 peripherals and ngspice together, compared with boards | Our own look at it. The [code](https://github.com/functions-lab/EmbedGym) is public since November 2026 and marked AGPL-3.0 | It passes the exam. Keep it out of a closed product's build |
| [esp32sim](https://github.com/mikroverk/esp32sim) | An open ESP32 simulator | Not examined beyond licence and dates | I2C, SPI and ADC examples run unchanged ESP-IDF binaries in its CI |
| [velxio](https://github.com/davidmonterocrespo24/velxio) | 19 boards, hosted by yourself | A way to run without a browser | A command with exit codes |
| [rigless](https://docs.rs/rigless) | Rust simulator with fault injection and a link to an outside circuit | Four chips | More chips, and version 1.0 |
| Virtual parts by Silicon Labs, built on Renode | A chip maker that supports its own models | Beta | General release, and other makers follow |
| [LLTA](https://github.com/tu-dortmund-ls12-rt/llta) | Open worst-case timing analysis | Cortex-M support not confirmed | Cortex-M4 or M33 models checked against hardware |
| [STM32 in QEMU](https://www.qemu.org/docs/master/system/arm/stm32.html) | Ordinary STM32 binaries would start | Clock-ready bits | The clock block leaves the list of missing devices |
