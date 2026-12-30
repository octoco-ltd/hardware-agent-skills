# Check access to test points and nearby packages

Use this screen when moving a part, adding probe lands or preparing a fixture. A board can pass DRC while a land without a courtyard occupies space a component or test tool needs. Read package drawings in SheetsData for the exact order code. Check the maximum body, tool diameter, pad tolerance and solder allowances against the source pages. Select the extra horizontal gap your fixture needs beyond the CAD outlines. Track missing drawings as open issues.

Run with the Python interpreter that provides KiCad 10 pcbnew. Supply every reference to inspect. This example assumes a project-specific 0.20 mm minimum.

```sh
python3 scripts/check_access.py trial.kicad_pcb --minimum-mm 0.20 --ref TP1 --ref R2
```

The script uses board coordinates and encloses the union of pads and same-side fabrication and courtyard drawing shapes in a rectangle. It checks each requested reference against all other footprints mounted on the same side. The output includes the file hash, nearest neighbour and every exception. Touching or overlapping boxes always need review. The process returns zero for a clear screen and a nonzero exit code on findings or invalid inputs.

A rotated component can leave unused corners in its rectangle. Check flagged pairs with the exact outline and tool sweep. A tiny land without a courtyard may underestimate the required space. Verify protruding through-hole pins, unmodelled bodies, access angles, vertical clearances, tolerances and fixture reach separately. Repeat against the board used for final plots.
