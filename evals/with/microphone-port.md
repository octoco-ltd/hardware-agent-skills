## 1

**Check cloth blockage first, then alignment and leakage.** Trace cloth → case inlet → optional vent and adhesive opening → compressed gasket → full PCB bore depth → bottom inlet → die. Check the package drawing, adhesive intrusion, seal continuity and alignment under clip load. [Path] §1.1.

Full-exposure margin = (1.00 − 0.80)/2 − 0.18 = **−0.08 mm**. Partial clipping is possible. Geometry alone cannot predict dB loss. Trial a locator limiting offset to 0.10 mm, or enlarge the compressed opening to 1.16 mm. Both boundaries need additional tolerance allowance and seal-land verification. [Stack] [Seal].

Use a fixed calibrated source, angle, distance, clock and gain with processing off. Record raw sweeps.

| Comparison | Isolates |
|---|---|
| Bare board → gasket → shell → vent if fitted | Assembly loss per stage |
| Unloaded → clipped with inlet clear | Mechanical loading |
| Same load, cloth flush → temporary stand-off | Occlusion |

Repeat across builds and fabrics. Compare band response and repeatability against an agreed mask before release.

## 2

**Withhold both claims.** Investigate path mismatch and cavity coupling, then membrane wetting or adhesive damage. Longer tubes lowered resonance in [Path] simulations, tables 1–3. Measure this design independently.

Trace each inlet through the membrane, adhesive, cavity, tube and seal to its microphone. Trial a removable divider and matched shorter tubes separately. Check minimum open area and seal continuity under compression.

Use an equidistant calibrated source, synchronised raw channels, fixed gain and no processing. Agree IP code, audio band, limits and wipe procedure first.

| Trial | Acceptance |
|---|---|
| Bare pair, assembled, then modified | Each response and relative level and phase within masks |
| Excite one inlet, block the other, then reverse | Leakage below agreed limit |
| Defined wipe agent, force and cycles, immediately and after drying | Repeat audio limits and inspect bonds |
| Complete units before and after conditioning | Pass applicable enclosure tests [IP] IEC 60529 |

Repeat across builds and report uncertainty. A [Vent] component rating alone cannot qualify the badge.
