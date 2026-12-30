# Check the actual bypass path

Compare the routed board with the device manufacturer's layout example. Check the recommended capacitor value, effective capacitance under bias, package, return pin and the exact example geometry in the [SheetsData](https://sheetsdata.com) datasheet or the original document. Record the page. Short placement distances can conceal long paths around a switch node, a plane cut or a blocked escape.

Run the [local path tool](scripts/local_path.py) for the supply pin to capacitor positive and then from capacitor return to the specified ground pin. Check input and output separately. Do this before handing the rest of the nets to the router. Repeat it after every automated route and refill. Compare the same endpoints and limits. Lock useful manual paths and recheck the other loads that share the supply.

## Example

Use KiCad 10 to refill zones, save and run DRC with schematic parity. Use the Python interpreter with KiCad's pcbnew module for extraction and Python with NumPy and Shapely 2 for the search. The root validation environment has the analysis packages. When copying only this skill, install NumPy and Shapely 2 in a separate virtual environment. Run from this skill folder. Choose new file names for every extraction.

```sh
"$KICAD_PYTHON" scripts/local_path.py board.kicad_pcb feed.json --extract U3.5 C7.1
"$KICAD_PYTHON" scripts/local_path.py board.kicad_pcb back.json --extract C7.2 U3.6
python scripts/local_path.py board.kicad_pcb feed.json --limit-mm 3 --grid-mm 0.025
python scripts/local_path.py board.kicad_pcb back.json --limit-mm 3 --grid-mm 0.025
```

The example 3 mm budget is arbitrary. Use a sourced limit or label it as a comparison target. Only analyze trusted, fresh local exports. The SHA-256 field catches a changed board. Keep the geometry private.

## Interpretation

- Exit 0 reports a candidate length in mm from anchor to anchor along the named net on that face. The search uses eight directions and checks the whole polyline against the modeled copper. It can overstate shortest distance. A valid path by itself says nothing about current distribution, inductance, usable trace width, stability or noise.
- Exit 1 with a review result means no qualifying path was demonstrated. Inspect the geometry, try half the grid spacing and record both results. The search stays one grid step inside copper and omits via annuli as added copper. Narrow tracks and thermal spokes can be missed. Treat extraction errors or unsupported geometry as unresolved too.
- Scope covers named, unique SMD pads on one outside face, straight tracks, pad outlines, saved zone fills and circular drills. A path through an internal plane needs a separate multilayer check including transitions. Check board cutouts, copper graphics, unfilled zones, unusual drills, offsets and stack details manually. Never use this screen to override ERC, DRC or a failed transient test.

See [PCB routing](SKILL.md) for the KiCad manual, layout references and candidate comparison procedure.
