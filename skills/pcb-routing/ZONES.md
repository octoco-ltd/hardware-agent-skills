# Check the saved copper against its plots

A run with `--refill-zones` can pass in memory while the saved board still lacks zone polygons. KiCad's CLI documents a separate `--save-board` flag. Check both the saved and refilled designs. Use KiCad 10 with the complete project, libraries and custom rules in place. See [KiCad PCB Editor, Filling Zones and Design Rule Checking](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.pdf) and confirm flags with `kicad-cli pcb drc --help`.

1. Preserve the original and run DRC without refill to capture any discrepancy. In a working revision, refill all zones in PCB Editor and save. Reopen the file. Review any unexpected islands or keepouts and confirm every intended plane still exists.
2. Run both checks below on the saved revision and resolve discrepancies. Use fresh output locations. Export from that exact file without a plot-time refill. This two-layer example shows only copper. Include every internal copper layer on a multilayer board and regenerate the entire fabrication set, including drills.
3. Run [the zone comparison](scripts/check_zone_plots.py) with KiCad 10's Python and its `pcbnew` bindings. Keep the board and plots unchanged during inspection.

```sh
kicad-cli pcb drc --schematic-parity --severity-all --exit-code-violations -o saved.rpt demo.kicad_pcb
kicad-cli pcb drc --schematic-parity --severity-all --exit-code-violations --refill-zones -o refilled.rpt demo.kicad_pcb
kicad-cli pcb export gerbers --layers F.Cu,B.Cu --precision 6 --no-protel-ext -o plots/ demo.kicad_pcb
python3 scripts/check_zone_plots.py demo.kicad_pcb plots/
```

The comparison requires default-origin metric 4.6 X2, positive polarity, standard layer names and same-stem `.gbr` files. Each enabled copper layer needs a plot containing copper operations. Every copper zone needs the filled marker and positive-area polygons on each applicable layer. Rule areas are skipped. Every contour, including repeated ones, must appear as a closed G36/G37 region with identical ordered vertices after reversing Y. On a design intentionally using no copper zones, add `--expect-no-zones` to require zero zones instead. That checks only plot presence, metadata and copper operations.

Exit 0 passes this narrow check. Exit 1 requires review of the JSON for missing copper, incomplete or unsupported output, or unexpected zone presence. Exit 2 means inspection failed. Treat every nonzero exit as a hold. The script reads saved polygon data directly. It cannot establish fill freshness. Different origins, curve commands, fracture patterns or point order can require manual comparison. Extra regions, net connectivity, full Gerber rendering, pad and track equivalence and drill registration need independent review. Inspect the final archive in a separate viewer.
