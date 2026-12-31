# Free simulators: which one, how to run it, and what it got wrong

Checked on 31 December 2026. **Ran** means that we installed and ran it on Ubuntu 24.04. **Documented** means that its maker says so and we did not run it. Versions age: see [the watch list](WATCHLIST.md).

## Which one

| Firmware | First choice | Second | Not shown by either |
| --- | --- | --- | --- |
| Zephyr application | `native_sim` with Twister, sensors behind emulated I2C and SPI [Zephyr] | Renode for the real binary; QEMU `mps2/an505` with `-icount` | CPU load (code takes no time in `native_sim`), clock setup, the chip's own drivers |
| STM32 and other Cortex-M without an operating system, or with FreeRTOS | Renode with Robot Framework (ran) [Renode] | Logic on the PC | Clock mistakes on the F4 and similar models, converter timing |
| ESP32, S3, C3 | ESP-IDF `linux` target or plain PC tests for logic; Espressif's QEMU for boot, partitions, flash and eFuse (ran) [ESP] | Renode for Zephyr on ESP32 | In QEMU: I2C, SPI, ADC, pin routing, Wi-Fi, Bluetooth, watchdogs (Espressif says that the timer-group ones are emulated; none fired in our runs) |
| RP2040 | rp2040js (ran) [RP2040] | PC tests | Writing flash |
| RP2350 | PC tests | See the watch list | The chip |
| AVR | simavr (ran) [simavr] | avr8js, a library | Analogue behaviour, fuses, brown-out |
| Control loop of a converter or motor | The same C code on the PC against ngspice's shared library (ran), or an averaged model | The binary in Renode with a circuit model in C# (ran) | Dead time, ringing, EMI, saturation, unless modelled |
| Bluetooth on nRF52, nRF53, nRF54L | BabbleSim with Zephyr [BabbleSim] | Bumble as the other side | Range, crystal error. No I2C, SPI, ADC, PWM or watchdog models |
| Bootloader and updates | MCUboot's own simulator with slow tests on (ran), then the real bootloader on `native_sim` with power cuts | Renode; Espressif's QEMU with an eFuse file | Flash wear, brown-out writes, real option bytes |

Upstream QEMU's STM32 boards have no I2C, DMA, flash interface, watchdog or clock-ready bits. [QEMU] Closed or metered services upload the firmware: ask before using one.

## What they got wrong

| We did | It said | Truth | So |
| --- | --- | --- | --- |
| Left out the PLL setup, STM32F405, Renode 1.17.1 | Same output as the right firmware | The chip runs at 16 MHz | Timers there have fixed speeds (10 MHz, SysTick 72 MHz). Set them yourself and read the clock registers back |
| Never switched the outputs on (`MOE`), same | Control loop works | The pins stay off | The register is only logged. Test for the log line |
| Read the converter without writing `SQR1`, same | Renode crashed | Works: the reset value is valid | Conversion time is also fixed at 100 µs |
| 12,000 instructions in a 100 µs handler, same | Fine at 100 and 125 MIPS, starved at 50 | Depends on the chip | Set `PerformanceInMips` on the slow side. The default is 100 for every chip |
| Right STM32F405 clock setup, QEMU 8.2.2 | Hangs for ever | Works | The clock block is not modelled |
| Scanned I2C with nothing attached, Espressif's QEMU 9.2.2 | A sensor at 0x48 reports 25 °C | Nothing there | A driver for it would "pass" |
| Wrote SPI or read the ADC, same | Hangs for ever | Works | Always use `timeout` |
| Hung a program on purpose, ESP32-S3, same, watchdogs of 5 and 30 s on | Still hung after 20 minutes | The watchdogs reset it. Espressif says that the timer-group watchdogs are emulated and the RTC one isn't; here neither the 5 s task watchdog nor the 30 s RTC watchdog did | Test every watchdog on the board. A hang test here proves nothing |
| Left out the PLL, LabWired 0.28.0 | 1998 ticks | About 190 | Fixed CPU clock |
| Read an unconnected ADC pin, same | A plausible ramp | Nothing there | Invented input |
| Switching converter at 0.5 µs steps, ngspice 42 | 720 mV ripple | About 100 mV at finer steps | Halve the step until it stops changing |

"Truth" comes from the maker's manuals and from calculation. We compared nothing with a board.

## Commands that worked

**Renode 1.17.1.** Portable, no root, brings its own .NET.

```sh
curl -sSL -o renode.tgz https://github.com/renode/renode/releases/download/v1.17.1/renode-1.17.1.linux-portable.tar.gz
mkdir renode && tar xf renode.tgz -C renode --strip-components=1
pip install robotframework==6.1 robotframework-retryfailed==0.2.0 psutil==5.9.4 'pyyaml==6.0.*' 'telnetlib3==2.0.*'
timeout -k 5 300 renode/renode-test my.robot </dev/null
```

- After a script error it waits for input for ever: `</dev/null` and `timeout`.
- The portable `renode-test` writes its results into the current folder and ignores `-r`.
- `logFile` starts a new file each time and numbers the older ones.
- A C# model loads with `include @Model.cs`, without a build. [The example](examples/regulator/BuckPlant.cs) shows a clocked one.
- Let the firmware print `t:5`, not `t=5`: Robot Framework reads `=` as a named argument.

**MCUboot's simulator.** 37 tests in 75 s on one core. From 2.5.1 the slow power-cut tests are skipped and still print "ok" unless the variable is set. Up to 2.5.0 they run unless `MCUBOOT_SKIP_SLOW_TESTS` is set. Select the features that your bootloader uses.

```sh
git clone --depth 1 https://github.com/mcu-tools/mcuboot && cd mcuboot
git submodule update --init --depth 1 && cd sim
MCUBOOT_RUN_SLOW_TESTS=1 cargo test --features sig-ecdsa,swap-offset -- --test-threads=1
```

**Fuzzing a parser.** `clang -g -O1 -fsanitize=fuzzer,address,undefined parse.c fuzz.c -o fuzz && ./fuzz -max_total_time=20`. On a 12-line parser it found a buffer overflow in 0.17 s that gcc's analyser, cppcheck and clang-tidy had not reported.

**AVR.** `timeout 60 simavr -m atmega328p -f 16000000 firmware.elf`

**ESP32 in Espressif's QEMU.** Install it with `idf_tools.py install qemu-xtensa qemu-riscv32`.

```sh
timeout 60 qemu-system-xtensa -nographic -machine esp32 -m 4M -drive file=flash.bin,if=mtd,format=raw \
  -global driver=timer.esp32.timg,property=wdt_disable,value=true
```

The last line switches the timer watchdogs off, and `idf.py qemu` does the same. [IDF]

**QEMU, any board.** Add `-d unimp,guest_errors -D qemu.log` and limit the file: it reached 1 GB in seconds. `-icount shift=N` makes the timing repeatable, not true.

**ngspice as a library.** Supply every callback of `ngSpice_Init`. With one missing it silently delivered no data.

## Sources

- [Renode] release 1.17.1 and changelog. The false results are our own runs.
- [Zephyr] native_sim documentation: no hardware registers, code runs in zero simulated time.
- [QEMU] STM32 boards, list of missing devices.
- [ESP] Espressif's QEMU page: chips and missing peripherals.
- [IDF] ESP-IDF 6.1.1, the command that `idf.py qemu` builds.
- [RP2040] rp2040js repository.
- [simavr] simavr repository.
- [BabbleSim] nRF hardware models, implementation status.

[Renode]: https://raw.githubusercontent.com/renode/renode/master/CHANGELOG.md
[Zephyr]: https://docs.zephyrproject.org/latest/boards/native/doc/arch_soc.html
[QEMU]: https://www.qemu.org/docs/master/system/arm/stm32.html
[ESP]: https://raw.githubusercontent.com/espressif/esp-toolchain-docs/main/qemu/README.md
[IDF]: https://raw.githubusercontent.com/espressif/esp-idf/v6.1.1/tools/idf_py_actions/qemu_ext.py
[RP2040]: https://github.com/wokwi/rp2040js
[simavr]: https://github.com/buserror/simavr
[BabbleSim]: https://raw.githubusercontent.com/BabbleSim/ext_nRF_hw_models/main/docs/README_impl_status.md
