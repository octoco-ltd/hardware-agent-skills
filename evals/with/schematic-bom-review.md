## 1

**Hold the order.** U1 is TMP116AIDRVR, DRV top view. Correct these nets.

- **SCL/SDA** — U1.1 carries SDA but expects SCL. U1.6 carries SCL but expects SDA. Correct the mapping through to the controller and verify exported connectivity. Keep the fitted bus pull-ups.
- **IRQ** — U1.3 is open-drain ALERT. With R7 omitted, IRQ lacks a defined high. Fit R7 to a compatible rail and verify sink current, logic levels and rise time. [TMP116] §5 p.3 explicitly requires a pull-up when used, despite ambiguous wording in §8.1.1.1 p.32.
- **Exposed pad** — Remove 3V3. A soldered pad must float or connect to ground. Check paste and copper before release. For precision on a rigid board leave it unsoldered. [TMP116] §§9–10.1 p.36.

U1.2 ground and U1.5 at 3.3 V are consistent. U1.4 grounded selects seven-bit 0x48. Check for collisions and confirm the fitted 100 nF bypass sits beside V+ and ground. [TMP116] §§5, 6.3, table 2 and §9.

Verify artwork and run ERC. On first power-up, scope V+, read 0x48 and trigger and clear IRQ.

## 2

**Block the field build.**

- **U2 identity** — Resolve TMP116AIDRVR versus TMP117AIDRVR. Both use DRV. Approve one exact device, update the symbol and BOM, then check firmware identification at 0Fh. [TMP116] §7.6.1.10 and [TMP117] §7.6.11.
- **U2.5 V+** — Both allow 5.5 V maximum in operation. Continuous 5.8 V exceeds this by **0.3 V**. The 6 V figure is a stress limit. Regulate V+ within the selected operating range including tolerance and transients. Both datasheets §§6.1, 6.3.
- **U2.4 ADD0** — Strap to ground, V+, SDA or SCL for a unique address. Both §5.
- **C9** — Fit the required supply bypass. Both §9 recommend 100 nF close to V+ and ground.
- **R1** — Two conflicting fitted values cannot specify one placement. Resolve the field variant and export a single approved row. [CAD] BOM export.

Remaining nets, R1 function and layout are unavailable. Check bus levels, pull-ups, pad, placement and ERC before release. Verify the corrected rail under load, device ID, address and communications on first articles.

## 3

**Smaller model with the new step. 7 of 7 points. Judged a little better.**

* The same three blockers. It tells the customer to "have the assembler confirm this before you pay". The order text asks for the confirmation and gives the 12 hours for the LEDs.
* Cites the change notice itself: 1.9 ± 0.1 mm "under the same order code". "Do not count on receiving old -00 stock."
