# Trace each plug orientation

A reversible USB 2.0 receptacle selects one of two pad pairs. Adding all the copper on each net can hide a long detour on one orientation. For a direct board short, review both paths to the next component and the complete short between the duplicate contacts. [USB, Table 3-4, note 1][USB]

1. Look up the exact receptacle, protection device and receiver in [SheetsData](https://sheetsdata.com). Use `read_datasheet` to locate the pad map, drawing view and routing limits. Open the manufacturer's drawing and compare pin IDs, mirrored views and internal connections against the fitted schematic. If unavailable, check the manufacturer documents directly. Preserve the revision, page and verified pin order.
2. Run the [saved-route checks](ROUTES.md) and KiCad DRC with filled zones and schematic parity. Select both nets **positive first**. Use each orientation's physical pads at the same connector and an explicit destination on each net. Stop at the near side of any series component. Inspect the downstream section separately.
3. Run [oriented_pair.py](scripts/oriented_pair.py) from the skill directory with KiCad 10's Python. Replace the sample pad IDs and limits with the design's evidence. Lengths are in mm. Only the 3.5 mm link recommendation below comes from the USB example. The other numbers are illustrative.

```sh
python3 scripts/oriented_pair.py demo.kicad_pcb USB_P USB_N \
  --a J1.A6 J1.A7 --b J1.B6 J1.B7 --to U2.4 U2.5 \
  --via-mm 0.75 --max-path 15 --max-skew 0.3 --max-vias 2 \
  --max-stub 2 --max-link 3.5
```

## Read the report

- Each orientation lists the **active path** from each selected pad to its target. The tool adds planar centreline length and a supplied length per full transition. Skew is the absolute difference between the two totals. Review unequal active via counts even when lengths match. Inspect via spacing and return paths separately. [TI, §3.9][TI]
- Use the finished stack's copper-to-copper span for `--via-mm`. Sweep the fabrication extremes. The nominal board thickness in the report provides context only. Pad shapes, barrel fields, dielectric differences, internal contact lengths and component delays need a separate timing model.
- The **stub** is the unused branch, from the junction to the inactive pad. It can be zero when that pad lies on the active path. The **link** spans both connector pads on one net. Two 2 mm arms can each meet a 2 mm stub limit while their 4 mm link exceeds 3.5 mm.
- For a USB Type-C receptacle with separate Dp1/Dp2 and Dn1/Dn2 landings shorted on the board, USB-IF recommends a maximum 3.5 mm shorting trace near the receptacle. This screen counts via travel in that comparison as a conservative review choice. Check both reported planar and total lengths. Verify any alternate implementation separately. [USB]
- Archive JSON with the saved board. Exit 0 means the supplied geometry checks passed. Exit 1 requests review when a limit is exceeded or the two active paths have unequal via counts. Invalid inputs or unsupported topology abort the run. Treat any failed run or missing report as a hold.

## Scope

Use two copper layers, straight tracks, through vias and distinct single-face SMD pads. Each net must form a single tree whose copper is covered by the two inlet-to-target paths. The graph splits centreline segments at exact tee endpoints, pad centres and vias, and cross-checks KiCad connectivity. Inline protection pads can lie on those paths. It rejects missing or ambiguous endpoints, loops, disconnected copper, off-centre landings, unused spurs and selected-net zones. If pads use the Type-C pin names A6, A7, B6 and B7, supply them in that order. Independently verify all other numbering conventions.

This check cannot establish which contacts a real plug mates, detect every copper shortcut inside pads, or assess field coupling, delay, impedance or compliance. Inspect the full layout and return planes. Use the [pair corridor check](PAIR.md) on unbranched net sections. Validate signal quality with the approved stack, connector and cable in both orientations.

## Sources

- [USB] USB Type-C Cable and Connector Specification, Release 2.5, March 2026, p. 76, Table 3-4 and note 1. USB 2.0 receptacle contacts and shorting recommendation.
- [TI] High-Speed Interface Layout Guidelines, SPRAAR7J, §3.9, p. 12. Matching via counts on high-speed differential signals.

[USB]: https://www.usb.org/document-library/usb-type-cr-cable-and-connector-specification-release-25
[TI]: https://www.ti.com/lit/an/spraar7j/spraar7j.pdf
