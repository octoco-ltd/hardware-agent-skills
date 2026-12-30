# Register straight links between parallel boards

Use this screen for independent, loose round wires fitted after both boards are located in a fixture. A header, pre-soldered pin, nonparallel stack or compliant contact needs its own constraints. Confirm the assembly drawing and the intended net pairs from both schematics first.

With KiCad 10's Python environment, run from this skill directory.

```sh
python3 scripts/check_links.py upper.kicad_pcb lower.kicad_pcb links.json
```

Replace the synthetic example limits and SHA-256 digests with those of the reviewed revision. In `source`, record the wire drawing, finished-hole specification, tolerance stack and fixture basis or reference a local review record. Use SheetsData `read_datasheet` for the exact wire order code when available. Check the manufacturer's drawing directly if the lookup lacks limits.

```json
{
  "units": "mm",
  "source": "Synthetic example only",
  "upper": {
    "sha256": "<upper file SHA-256>", "origin": [10,20], "offset": [0,0],
    "rotation": 0, "mirror_x": false,
    "bore_minus": 0.1, "position_error": 0.03, "extra_thickness": 0.1
  },
  "lower": {
    "sha256": "<lower file SHA-256>", "origin": [40,50], "offset": [1,1],
    "rotation": 90, "mirror_x": true,
    "bore_minus": 0.1, "position_error": 0.04, "extra_thickness": 0.1
  },
  "wire_max": 0.6, "gap_min": 7.1, "assembly_error": 0.1,
  "radial_reserve": 0.04, "max_tilt_deg": 0,
  "links": [
    {"upper": ["P1","1","SEND"], "lower": ["P8","1","IN"], "target": [2,3]},
    {"upper": ["P1","2","RETURN"], "lower": ["P8","2","COMMON"], "target": [-1,5]}
  ]
}
```

- Use KiCad absolute pad coordinates. Subtract `origin`, invert Y to point up, optionally negate X, rotate counterclockwise by 0°, 90°, 180° or 270°, then add `offset`. For example, (12,17) above and (38,51) below both reach (2,3). Supply each nominal `target` independently from the assembly drawing. Provide exact reference, pad and net strings for every pair. A second off-axis pair helps catch reflections.
- `bore_minus` is the loss in **diameter** from the design drill to the guaranteed minimum finished opening. `extra_thickness` bounds deviation either way from the thickness in each board file. `gap_min` is the least clear face-to-face separation. Include plating and cut-end burrs in `wire_max`.
- Add the two hole position errors and relative fixture error as worst-case **radial** distances. Convert independent X/Y limits by hypotenuse. Include datum error and rotation at the furthest hole. Reserve extra radial space per bore for straightness and assembly. Only allow tilt if the fixture, solder process and swept clearances permit it. Zero disables that option.

## Read the result

For minimum bore radii r and s, total offset d, wire radius w and reserve a, a vertical wire has spare radius `min(r, s, (r+s−d)/2) − w − a`. This is the largest circle inside both openings. Alternatively, aim through both bore midplanes. Divide d by their minimum separation for slope q. At each face of a board of maximum thickness t, the axis moves by up to `t q/2` and the oblique wire extends `w √(1+q²)` farther. Subtract both and the reserve from each radius. The two constructions bound feasible choices without searching all angles.

- **PASS (0)** means each declared pair has positive spare for at least one permitted construction. **REVIEW (1)** means neither was demonstrated for some pair. Check a gauge, improve registration or adjust holes and lands before accepting a different allowance.
- **HOLD (2)** covers incomplete or inconsistent inputs and unsupported geometry. Require circular open plated bores with concentric circular lands, positive mask exposure beyond the hole and no pad paste on both faces. A changed net, reused pad or join between distinct nets on one board also holds the check.

Inspect final drills, masks, annular rings, DRC, electrical continuity, insulation and clearances separately. Verify wire length, approach path, accessible joints and solder fillets on a sample. The checker cannot establish that inputs are complete, locate an omitted obstacle or qualify a joint.
