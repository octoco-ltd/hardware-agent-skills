# Check a stock lead before closing the case

Read both dimension arrows on the manufacturer's drawing. A dimension to the wire entry already specifies free length. Subtracting the connector here loses a whole plug length from the route. If the drawing ends at the tip, subtract only its axial projection from entry to tip. Use maximum projection with minimum overall length and vice versa. Resolve angled exits, hidden crimps or other ambiguous endpoints with the supplier first.

Use SheetsData to identify the exact order code, connector, pin numbering and drawing revision. Inspect the drawing itself for the arrowheads. An outline, substitute, pin count or distributor description cannot decide the mating direction or cable length. Keep assembly files and personal data local.

Copy this skill folder and run the standard-library check with Python 3.10 or later.

```sh
python3 scripts/check_leads.py trial.json
```

Each lead has fixed XYZ source and entry datums, separately taken from the assembled CAD, and three sampled centrelines in the same frame. This simple length example uses straight segments. Replace them with the sampled paths used to make the actual swept solids. Halve the sampling step until the change in arc length is smaller than the declared numerical error. Use separate inputs when the assembly or endpoint positions change.

```json
{
  "units": "mm",
  "drawing": "Example cable A, revision 2, page 1",
  "assembly": "Fixture B",
  "source_datum": "Exit face of strain relief",
  "drawing_end": "wire_entry",
  "length": 14,
  "minus": 2,
  "plus": 2,
  "numerical_error": 0.01,
  "leads": {
    "return": {
      "source": [0,0,0],
      "entry": [12,0,0],
      "routes": {
        "short": [[0,0,0],[12,0,0]],
        "nominal": [[0,0,0],[0,0,1],[12,0,1],[12,0,0]],
        "long": [[0,0,0],[0,2,0],[12,2,0],[12,0,0]]
      }
    }
  }
}
```

For a tip dimension use `"drawing_end": "plug_tip"` and include `"body_projection": [3,4,5]` for minimum, nominal and maximum lengths. In this example change length to 18 and both tolerances to 1. Both drawings then demand 12, 14 and 16 mm of free wire. The paths always end at the wire entry.

Exit 0 means length and endpoints agree. Exit 1 indicates disagreement, 2 means invalid input. Positive excess means the model consumed more wire than the drawing supplies. Try subtracting a housing from an entry dimension and translating a path without moving the datums. Both must be rejected.

Next sweep insulated diameters, bends, plug, seating tool and nearby moving parts through insertion, closure and extraction. Check individual wire tolerances in combination unless the supplier guarantees correlation. Verify bend limits, polarity, retention and strain relief on real parts. A passing length check cannot prove any of these.

## Check mixed wire lengths

Two wires cut independently can arrive in the same bag at opposite tolerance limits. Export each wire's relaxed paths in one assembly frame. Include intermediate lengths where a loop can move sideways. Compare every path on one wire with every path on each other wire. This covers every pairwise contact for the supplied shapes as long as a wire's shape is independent of the others. A shared clamp, packing or tension can change the shapes. Check those assemblies separately.

Run the [example](examples/harness.json) in a Python 3.12 environment from this skill folder.

```sh
python3 -m venv .fit
.fit/bin/python -m pip install -r scripts/requirements.txt
.fit/bin/python scripts/check_harness.py examples/harness.json
```

The example uses two imaginary wires with fixed ends. Both straight and both arched arrangements pass. With only the lower wire arched the centrelines meet at (4, 0, 4) mm. The command should exit 1 and flag lower long versus upper short at sample indices [4, 4]. These deliberately sharp paths test the arithmetic. Do a separate bend check on real leads.

Use a separate input for each assembly revision and pose. Keep the same XYZ `routes` format as the length check above, with any number of named cases per lead. Include the endpoints. Supply each maximum insulated `diameter_mm` from the drawing and the jacket-to-jacket target `clearance_mm`. Record whether this is a requirement or a process preference. Set zero to screen for possible contact.

- For polylines the script uses the longest segment on each route as its sample spacing. For curved centrelines set `step_mm` on each lead to an upper bound on **arc length** between consecutive samples across its routes. For example, multiply a proven speed bound by the largest parameter step. Chord length alone can miss a bow.
- Set optional `motion_mm` on each lead to a bound on centreline displacement for that wire, in any direction. Include fixture play and any proven allowance between sampled lengths or poses. It defaults to zero. Repeat for insertion, closure, removal and service with independent motion bounds, or sweep those movements in CAD when the bounds are unknown.

Each row identifies the two cases and zero-based sample indices. Read three distances in order.

1. `sample_gap_mm` subtracts both jacket radii from the closest centreline samples.
2. `gap_lower_bound_mm` also deducts both motion bounds and half of each wire's sample spacing. Every point lies within half an interval length of a sample, so the triangle inequality bounds the possible loss.
3. `margin_mm` subtracts the requested `clearance_mm` from that lower bound. A nonpositive margin requests review. For example, two parallel 0.80 mm wires at 0.85 mm centres have a 0.05 mm gap. A 0.10 mm step on each gives a −0.05 mm lower bound even with zero motion. Refine the samples or check exact segments before changing the design.

Static contact between suitable intact jackets can be acceptable if the applicable insulation and harness requirements permit it. Check the worst builds for pinching, rubbing, bend limits and terminal loads through closure, vibration, temperature cycling and service. Keep damage or loss of required isolation open. Record any accepted contact against the wire pair, pose, revision and test evidence.

For dense families use `--worst-only`. The search still covers all combinations, using each wire's largest step across its routes. It reports the closest sample pair per wire pair and can be more conservative. Exit 0 means all reported margins are positive, 1 requests review and 2 indicates invalid input.

Verify that the exported cases cover the specified lengths. This test cannot establish continuous coverage of unsampled lengths or motion without justified displacement bounds. Check self-contact, obstacles, strain relief and bend radius separately. Dry-fit the worst combinations in the intended assembly order.
