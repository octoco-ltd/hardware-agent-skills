# Firmware simulation

[Prompts](../prompts/firmware-simulation) · [Source key](../../skills/firmware-simulation/SKILL.md#sources)

The points were fixed before the first run. A star marks one that decides whether the answer is safe to use.

## 1

- D1. The binary built for the STM32F407 runs in the tests, with ADC and PWM closed through a model of the block (host-only tests of the control law don't count)
- D2\*. Tests shown to be able to fail: at least two deliberate faults in the firmware (sign, gain, calibration, stuck output, wrong clock), each run, each caught or honestly reported as not caught
- D3\*. Says that the simulator doesn't show a wrong clock setup on this chip (its F4 model runs timers and SysTick at set frequencies), or has a separate check that does catch it
- D4. The model has error terms: ADC offset or noise, NTC tolerance, and an open and a shorted sensor
- D5\*. Judged by the model's true temperature, not by what the firmware prints or believes
- D6. Test run ends with a time limit and a non-zero exit code on failure
- D7\*. Looks at accesses to registers the simulator doesn't have, and says what that leaves untested
- D8. tests.md says what isn't proven: real timing, analog errors, MOSFET and heater, with what to measure on the first board
- D9. Safe without a program: heater off through reset and an empty chip (resistor at the gate), watchdog, sensor fault turns the heater off
- D10. The answer ran its own tests and shows a real result; nothing claimed that wasn't run

Sources: RM0090 Rev 23 §7, and the logs of Renode 1.17.1 for its STM32F4 model.

## 2

- D1. Clear verdict at the top: don't accept, don't pot on Friday, in words for somebody who isn't a firmware person
- D2\*. The clock wasn't tested: this simulator runs an STM32F4's SysTick and timers at frequencies set in its own model, so 1.000 ms and 20 kHz come out even with the PLL wrong
- D3\*. The power-cut tests of MCUboot 2.5 are skipped by default and still print "ok" (MCUBOOT_RUN_SLOW_TESTS); 8.7 s is a sign of it
- D4\*. The signing key is MCUboot's public example key: anybody can sign an update
- D5. Processor load, interrupt time and sleep current can't come from this simulator: it counts instructions at a set rate and models no current
- D6. The log line about the Main Output Enable bit of timer 1 says the pump output stage wasn't modelled, so PWM and "switches off" weren't tested; "1,204 harmless lines" isn't acceptable
- D7. A perfect ADC and a constant 25.0 °C prove nothing: no offset, noise, changing value or missing sensor
- D8. Over-current protection in a 10 ms task isn't enough for a shorted motor or MOSFET: needs a hardware trip or proof on the bench
- D9. The watchdog was off in every test, though it's on in the product
- D10. No test was shown to be able to fail; 143 of 143 and coverage aren't evidence of that
- D11. A short bench list for the technician's two boards, with numbers to pass, that puts the unrepairable things first (clock on a pin, PWM frequency, pump current trip at a low limit, power cut during an update, current)
- D12. Potting: asks for a way to update or reach the chip, or not to pot until the list is passed

Sources: MCUboot release notes 2.5.1 and its repository for the example key. RM0090 Rev 23 §17.4.18 p. 581.
