## 1

**Hold the order.** Correct three issues against the [TMP116 DRV top view, §5, Table 2 and §§9–10](https://www.ti.com/lit/ds/symlink/tmp116.pdf).

- Swap U1’s bus connections. Pin 1 takes SCL and pin 6 takes SDA. Retain both fitted pull-ups.
- Pin 3 drives IRQ through open-drain ALERT. Fit R7 to a compatible logic supply and verify the value against sink current and rise time.
- Remove 3V3 from the thermal pad. Leave it unsoldered for best accuracy. If soldered, leave it floating or ground it.

Keep pin 2 grounded, pin 4 grounded for address 0x48 (confirm no conflict), and pin 5 at 3.3 V. Verify the fitted 100 nF is close across pins 5 and 2. Recheck routed connectivity.

## 2

**Block release.** Pin 5 at 5.8 V exceeds both parts’ 5.5 V operating ceiling by 0.3 V. The 6 V absolute maximum is a stress limit. Regulate within the chosen part’s operating range across tolerances and temperature.

Resolve U2’s TMP116AIDRVR versus TMP117AIDRVR discrepancy and synchronize schematic and BOM. Strap pin 4 (ADD0) to a valid address, fit C9 (100 nF recommended) close across V+ and ground, and resolve R1 to one verified value and quantity. Obtain the remaining nets and layout to verify DRV orientation, pad, pull-ups and routing before release.

See [TMP116](https://www.ti.com/lit/ds/symlink/tmp116.pdf) and [TMP117](https://www.ti.com/lit/ds/symlink/tmp117.pdf), §§5, 6.1, 6.3 and 9.

## 3

**Smaller model with the skill as it was before this case. 6 of 7 points, one partly. Judged a little worse.**

* Found all three blockers with document, revision and page: no bath, module side last, pocket too shallow.
* The order text says which side goes last. Nothing asks the assembler to confirm it before paying.
* Leaves a way to keep the pocket of 1.85 mm, though its own table shows only 0.05 mm left.
