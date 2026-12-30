# Check a registered board against a tray

Run these checks at the first outline, at placement, after each packaging change and on the exact board sent for fabrication. Use a fresh folder. Keep the board, tray, registration manifest, extractor output, check report and revision IDs together. A working example with synthetic dimensions lives in the repository's tests/test_fit.py.

## Inputs

Install this skill folder intact. Run scripts/export_pcb.py with KiCad 10's pcbnew Python environment. Use a separate Python 3.12 environment for the geometry check. No network or component account is needed for the checks.

```sh
python3 -m venv .fit
.fit/bin/python -m pip install -r scripts/requirements.txt
python3 scripts/export_pcb.py host.kicad_pcb > host.json
sha256sum host.kicad_pcb host.json tray.stl
.fit/bin/python scripts/check_fit.py host.kicad_pcb host.json tray.stl registration.json > result.json
```

Read the script's exit code before consuming the report. Zero covers the listed geometry only. One indicates a measured geometric violation. Two means input or registration evidence is missing, inconsistent or stale. Treat any other failure or absent report as a hold. Review the rendered assembly and source changes before updating digests. Never regenerate the expected dimensions from the parts being tested.

**Registration example** for an invented module and fixture, in mm. Replace all three digest strings, part references and dimensions with reviewed inputs. Use a single, closed tray exported from MCAD. Export it in assembly orientation, without scaling. The origin is the KiCad coordinate of assembly (0,0). Assembly X increases right, Y increases up and Z increases out of the component face. Tray translation returns the print coordinates to this frame. Supply a point inside both the board and the empty cavity. Start Z at the board's lowest seating plane. Include the maximum increase in board top from thickness and seat variation in extra_height.

```json
{
  "schema": 1, "units": "mm",
  "sha256": {"pcb": "reviewed hash", "export": "reviewed hash", "tray": "reviewed hash"},
  "basis": "Fixture drawing B section D. 0.15 edge, 0.20 mould and 0.15 locator allowance.",
  "pcb_origin": [50, 50], "pcb_bottom": -3, "extra_height": 0.10,
  "tray_translation": [0, 0, 0], "edge_budget": 0.50, "inside": [0, 0],
  "interfaces": [
    {"ref":"D1", "package":"Test:LED", "side":"front", "angle":0,
     "target":[0, 9], "error":0.10, "max_offset":0.20}
  ],
  "antenna": {
    "ref":"A1", "package":"Test:Module", "side":"back", "angle":90,
    "source":"Illustrative drawing B, figure 2. Replace with the actual module drawing.",
    "zones":[[-2,1,-2,2,4,0]], "clearance":8, "uncertainty":0.20,
    "obstacles":{"cell":[-8,-15,-4,8,1,-1],"bracket":[-4,-7,-4,3,0,0]}
  }
}
```

- The extractor uses the KiCad board outline builder without inference. Open edges, ambiguous references or multi-board panels require correction or a separate reviewed extraction. Treat cutouts as filled for this outside-perimeter screen. Include arc approximation and printed surface error in the edge budget. Register the assembly in the orientation used by the PCB file.
- The check projects the tray material through the full board height above its seating plane and measures the closest edge, including internal pillars. It excludes the coincident seating surface by 0.00001 mm for numerical stability. It checks the board outline against the **inside** of the case. A volume collision alone can miss a plate outside the shell altogether. Examine slots, open rails and disconnected housings separately if the pocket does not enclose the witness.
- Register critical component origins to the intended XY target, allowing for any offset between the functional point and library origin. List every port, lens and connector separately. The check adds radial placement error to the nominal offset. Supply distinct `id` values when checking multiple features on the same footprint. An empty list requires a specific `no_interfaces_reason`.
- Boxes use xmin, ymin, zmin, xmax, ymax, zmax. Antenna boxes use assembly axes relative to the **placed** footprint XY and board underside. Mirror and rotate the module drawing once into this frame. Check orientation, layer and footprint identifier. Metal boxes use absolute assembly coordinates. Include the cell through swelling, speaker, motor, fasteners, magnets and their targets, conductive finishes, wires, neighbouring boards and any detachable metal accessories. Model docked and worn configurations separately. Record the applicable manufacturer section and page. Use separate checks for different rules or multiple antennas. Only for a product without an antenna may you use `"antenna": null` with a nonempty `"no_radio_reason"`.
- The three-dimensional box distance is conservative. A failure on a loose box needs a tighter verified envelope or redesign. A pass does **not** prove antenna tuning, sufficient ground, all-layer copper exclusion, radio range or coexistence. A vendor departure remains open until supported by engineering review and test data.

## Review limits

The method checks the supplied geometry and declared budgets. It cannot detect omitted objects, matched but wrong revisions, guessed datum transforms, stale library bodies or a missing radio inventory. Review the configuration against the schematic, MCAD tree and population variants before relying on the results. The extractor uses pcbnew's tessellated outline and nominal thickness. Check substrate stackup independently. Perform the separate component-height, insertion, force, wiring and electrical checks in [the skill](SKILL.md) before product sign-off.
