## 1

**Only TMP117AIDRVR passes at 0–60 °C. Neither passes through 85 °C.** Using the worst-case 1.75 V at the sensor, [TMP116AIDRVR, §6.3](https://www.ti.com/lit/ds/symlink/tmp116.pdf) requires 1.90 V, a 150 mV shortfall in both versions. [TMP117AIDRVR, §6.3](https://www.ti.com/lit/ds/symlink/tmp117.pdf) requires 1.70 V through 70 °C, leaving 50 mV, and 1.80 V above 70 °C, leaving a 50 mV shortfall. Both allow 5.50 V, giving 3.65 V upper margin.

For 85 °C, guarantee at least 1.80 V at TMP117 during operation. Before selecting it, verify rail dips, guaranteed accuracy over temperature, conversion rate and current, I²C levels, DRV footprint and thermal mounting.

## 2

**Approve neither substitution.** Discard the mismatched summary. TI’s [TMP117, §5 and package drawings](https://www.ti.com/lit/ds/symlink/tmp117.pdf) identify YBG as a six-ball DSBGA. Its ball pattern cannot use the [TMP116AIDRVR WSON lands](https://www.ti.com/lit/ds/symlink/tmp116.pdf). Require the unnamed sensor’s exact order code, manufacturer pin table, electrical limits and land pattern before evaluating it.

For the existing board, evaluate **TMP117AIDRVR**. Both DRV variants use drawing DRV0006B, accept 3.3 V and match on pins 1–6 (SCL, GND, ALERT, ADD0, V+, SDA). Check the actual PCB, pad treatment, firmware defaults and device ID handling, then bench-test readings and alerts before approval.
