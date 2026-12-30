# Screen a routed pair

Run [check_pair.py](scripts/check_pair.py) in the Python environment bundled with KiCad 10. Select a saved board and two explicit net names. Repeat for each section separated by a series component. All arguments use millimetres. This example uses invented numbers for testing.

```sh
python3 scripts/check_pair.py demo.kicad_pcb USB_P USB_N --width 0.16 --gap-min 0.13 --gap-max 0.15 --max-outside 4 --max-skew 0.8
```

The gap is edge to edge. Width is the nominal CAD width. The checker projects parallel straight tracks from the other net onto each same-layer segment, clips the intervals and takes their union. It counts opposite drawing directions, diagonal segments and partial overlaps. It reports planar length, the corresponding unpaired length for each net and via count. A missing limit, unequal via count, width discrepancy or exceeded threshold returns a review finding and nonzero status. Missing copper and unsupported track types abort the run.

Use a single unbranched connection per net. If a reversible receptacle has duplicate pads, [check both orientations](ORIENTATIONS.md) before interpreting net-wide lengths. Manually check continuity, branch points and any foldbacks. Incidental parallel runs can overstate pairing. Arcs, pads, barrels, polarity swaps, component delays, dielectric transitions and plane interruptions need separate analysis. Planar skew can differ from electrical skew. Do not combine percentages across an entire channel. Keep the per-section readings and model the end-to-end path.

Use the approved interval for the finished stack. Coordinate rounding matters on diagonals. With 0.16 mm tracks, an offset of −0.212132 and +0.212132 mm on a 45° pair gives an edge gap of about 0.139999951 mm. An exact 0.14–0.14 check flags the whole span. Review the numerical boundary against the drawing. Never widen a fabrication limit just to clear an error.
