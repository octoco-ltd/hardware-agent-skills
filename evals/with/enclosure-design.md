## 1

**Hold the MJF order.** Assuming exact centring, use finished limits in mm.

| Feature | Minimum | Maximum |
|---|---|---|
| Board | 29.90 | 30.10 |
| Pocket | 30.15 | 30.65 |

Worst side gap is (30.15 − 30.10)/2 = **0.025 mm**, short by 0.075 mm. Minimum nominal pocket is 30.10 + 2 × 0.10 + 0.25 = **30.55 mm**. That leaves zero reserve. Add twice any independent centre offset allowance. Confirm the revised finished tolerance and gauge the narrowest section against a maximum board with actual locators. Recheck remaining walls and connector alignment. [Stack, fig. 5.5]

- **FDM** — Measure an oriented fit coupon. F370 accuracy at this span is ±0.20 mm at 95% dimensional yield. Layer lines can affect insertion. [FDM, Accuracy] [Snap, FDM]
- **SLA** — Obtain clear resin XY/Z limits after curing and polishing. The black resin example cannot qualify the guide. Test LED coupling and viewing angle. [SLA, Tolerances] [Optics, p. 2]
- **Moulding** — Quote finished limits including resin shrinkage and warp. Gauge both ends of the draft. [Mould, Size and Draft]

## 2

**Hold shipment and the IP67 claim.** These are calculated bounds in mm.

| Interface | Worst case | Proposed change |
|---|---|---|
| Seal | 1 − 0.86/0.95 = 9.47% to 1 − 0.70/1.05 = 33.33%, outside 15–30% | Keep loaded gap within 0.735–0.8075 including lift. Try 0.770 ±0.030. |
| Cap | Earliest stop misses trip by 0.07. Latest exceeds travel by 0.05. | Guide axially and stop against housing at 0.50 ±0.03 from first contact. |
| LED | Zero nominal gap risks package loading. | Retain pipe independently. Budget positive worst-case clearance unless contact is approved. |

Gauge the closed perimeter. Check gland fill, squeeze force, snap strain and retention against opening loads after cycling. Test centre and edge presses for trip, release and force. Check light output and bleed at extreme offsets. Obtain actual switch and LED limits. [Seal, fig. 5.3] [Snap, Best Practices] [Switch, Operation] [Optics, p. 2]

Inspect seams, controls, pipe and ports. Require passing IEC 60529 dust and temporary immersion tests on assembled units before claiming IP67. [IEC 60529](https://webstore.iec.ch/en/publication/2452) (see also IEC, *The new age of mobility*, IP ratings guide, p. 16)
