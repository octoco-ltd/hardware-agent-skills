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
