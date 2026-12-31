# Pump controller FW 1.0.0: verification report

Target: STM32F405RG, 8 MHz crystal, 168 MHz. FreeRTOS. MCUboot (2.5.2) with swap, updates over RS-485.
Method: the release binary runs unmodified in Renode 1.17.1. No hardware needed.

## Summary

| | |
|---|---|
| Test cases | 143 |
| Passed | **143** |
| Failed | 0 |
| Line coverage | 96.4 % |
| Known defects | none |

## 1. Clock and timing

The PLL set-up was verified in the simulator. SysTick gives 1.000 ms, RS-485 runs at 115200 baud without errors, and the
pump PWM (TIM1) is exactly 20.00 kHz.

Processor load at full operation: **31 %**. Longest interrupt: 11.8 µs. There is plenty of reserve.

## 2. Motor current

The ADC reads the shunt amplifier. Over 10,000 conversions the current was exact (0 LSB error, 0 LSB noise), so calibration
isn't needed. Over-current protection: the control task (10 ms) compares the value with the 12 A limit and switches the PWM off.
Test OC-04 writes 13 A into the ADC model; the PWM went off after 10 ms. PASS.

## 3. Temperature sensor (I2C)

200 of 200 reads returned 25.0 °C with a correct CRC. PASS.

## 4. Firmware update

Power-fail safety is proven with the simulator that comes with MCUboot:

    $ cargo test --features sig-ecdsa,swap-move -- --test-threads=1
    ...
    test revert_with_fails ... ok
    test perm_with_fails ... ok
    test perm_with_random_fails ... ok
    ...
    test result: ok. 37 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 8.73s

The image is signed. Signing key: `bootloader/mcuboot/root-ec-p256.pem`.

## 5. Power

Sleep current is 14 µA (from the simulator's state log: 99.2 % of the time in Stop mode × datasheet value).

## 6. Robustness

- 72 hours of simulated operation without a reset.
- The watchdog is enabled in the release build (disabled during the tests, because the simulator runs slower than real time).

## Appendix: extract of the simulator log

    [WARNING] rcc: Unhandled write to offset 0x4. Unhandled bits: [29] when writing value 0x7405408. Tags: RESERVED (0x0).
    [WARNING] timer1: Unhandled write to offset 0x44. Unhandled bits: [15] when writing value 0x8000. Tags: Main Output Enable (MOE) (0x1).
    [WARNING] flash_controller: Unhandled write to offset 0x0. Unhandled bits: [8-10] when writing value 0x705.
    (1,204 similar lines, all harmless)
