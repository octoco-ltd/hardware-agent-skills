# Inspect the zone under each route

Use this optional check when a two-layer design relies on a filled reference zone on the other face. A gap under a fast edge can force high-frequency current around the opening. The position matters. Five short openings near transitions and one long cut in the middle of a bus can produce the same percentage of coverage. [TI, §2.4][TI]

## Prepare the comparison

1. Name each critical net and its actual reference from the schematic. Use [SheetsData](https://sheetsdata.com) to locate the exact package, edge-rate limits and reference layout. Verify the pins, recommended returns and any intentionally cleared copper against the manufacturer's drawing. Use primary documents directly when a lookup is unavailable.
2. [Verify endpoints and routing scope](ROUTES.md). Check zone layer, net, clearance, priority, minimum neck and isolated islands. Refill, save and reopen. Run native DRC with schematic parity on the saved and refilled board. [Compare zone plots](ZONES.md) to that revision. A stored fill flag alone cannot establish freshness. [KiCad]
3. From this skill folder use KiCad 10's Python with `pcbnew` and [Shapely](scripts/requirements-plane.txt) in the same environment. Supply one or more exact routed net names and one exact reference. The example assumes an approved 0.20 mm radial zone clearance at round holes. Obtain the actual value from the resolved zone and board rules. If it varies, start with zero additional clearance and inspect each opening separately.

```sh
python3 scripts/plane_coverage.py example.kicad_pcb CLK DATA --reference GND --clearance 0.20
```

## Interpret the geometry

[The script](scripts/plane_coverage.py) projects each straight track centreline onto the saved reference zone polygons on the opposite layer. Read the JSON per signal and routing layer. All distances and board coordinates are in mm.

- `covered_mm` is travel inside or on the zone boundary. This excludes other tracks and pads of the reference net. Copper width, necks, disconnected islands and the rest of the return loop still require inspection.
- `own_via_mm` and `own_pth_mm` identify uncovered travel inside the net's own circular through-via or plated through-hole copper radius plus the supplied clearance. The trace must touch the centre, directly or by connected segments within that circle. An unrelated hole receives no allowance. The script assigns overlapping allowances once, to the via first. Oversized allowances can hide nearby cuts in these totals. Check actual clearances and nearby return stitching manually.
- `outside_mm` is all remaining uncovered travel. `outside_spans_mm` lists coordinates by segment. Consecutive spans may form one longer gap. Missing opposite-side zone coverage counts as uncovered. Offset or noncircular through pads stay in the uncovered result wherever the zone is absent. Round allowances use 128 chords per quadrant. Inspect tiny residuals at arc boundaries against the actual artwork.

Exit 0 means no uncovered centreline travel was found for the supplied signals. Exit 1 requests review, including openings at the selected net's own transitions. Exit 2 means the check could not run, for example because a requested net lacks tracks, a zone is unfilled, or an arc or multilayer board is outside the supported scope. Keep the JSON and board digest. A zero result cannot establish impedance, connectivity, emissions or timing.

## Decide what to change

For high-speed signals, inspect the complete outgoing and return path, the longest gap, reference changes and the distance to a suitable return via. Move a crossing, restore the plane or change the breakout where required. Preserve any mandated isolation or intentional pad relief. TI describes both return continuity and a specific case for removing copper under a large high-speed pad. Apply those recommendations only to the relevant interface. [TI]

For a short, slow sensor trace, also check source impedance, nearby switching edges and measured noise at worst load. For a supply, inspect current crowding, voltage drop, heating and transient loop area. [Assess each deviation](TRADEOFFS.md) against the application, with a stated margin and test. Keep mandatory constraints binding. Never infer a universal coverage threshold or extra layer requirement from this report.

## Sources

- [TI] High-Speed Interface Layout Guidelines, SPRAAR7J, §2.4 pp. 6–8 and §3.10 p. 12. Reference splits, transitions and pad discontinuities in high-speed designs.
- [KiCad] PCB Editor 10.0, copper zones, zone settings and design rule checking.

[TI]: https://www.ti.com/lit/an/spraar7j/spraar7j.pdf
[KiCad]: https://docs.kicad.org/10.0/en/pcbnew/pcbnew.pdf
