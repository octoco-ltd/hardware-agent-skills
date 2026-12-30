"""Read one PCB using the pcbnew Python interpreter shipped with KiCad 10."""

import hashlib
import json
import sys
from pathlib import Path

import pcbnew as k


def extract(path):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    pcb = k.LoadBoard(str(path))
    outlines = k.SHAPE_POLY_SET()
    if not pcb.GetBoardPolygonOutlines(outlines, False) or outlines.OutlineCount() != 1:
        raise ValueError("Need one closed, explicit board outline")
    contour = outlines.Outline(0)

    def point(p):
        return [k.ToMM(p.x), k.ToMM(p.y)]

    fields = {}
    for fp in pcb.GetFootprints():
        ref = fp.GetReference()
        if ref in fields:
            raise ValueError("Ambiguous footprint reference " + ref)
        fields[ref] = [
            *point(fp.GetPosition()),
            "back" if fp.IsFlipped() else "front",
            fp.GetOrientationDegrees(),
            fp.GetFPIDAsString(),
        ]
    if digest != hashlib.sha256(path.read_bytes()).hexdigest():
        raise ValueError("Board changed during export")
    return {
        "pcb_sha256": digest,
        "kicad": k.GetBuildVersion(),
        "edge_mm": [point(contour.CPoint(i)) for i in range(contour.PointCount())],
        "thickness_mm": k.ToMM(pcb.GetDesignSettings().GetBoardThickness()),
        "footprints": fields,
    }


if __name__ == "__main__":
    print(json.dumps(extract(Path(sys.argv[1])), allow_nan=False, sort_keys=True))
