# Two silent traps in KiCad's Python interface

Both were reproduced with KiCad 10.0.9. Neither raises an error, and both make a check pass that should fail. [The tests](https://github.com/octoco-ltd/hardware-agent-skills/blob/master/tests/test_kicad_traps.py) fail when a later version behaves differently. After an update of KiCad run them from the repository with its Python: `python3 -B -m unittest discover -s tests -p test_kicad_traps.py`.

**`LSET.AllCuMask()` hands out one shared object.** So do `FrontMask()`, `BackMask()` and the other ready-made sets. Remove a layer from it, and every later call in the same process returns the smaller set. A script that leaves out the front for one zone also loses the front for all others. Copy it first:

~~~python
layers = pcbnew.LSET(pcbnew.LSET.AllCuMask())
layers.RemoveLayer(pcbnew.F_Cu)
~~~

**`BBox(clearance)` ignores the clearance on a compound shape.** `pad.GetEffectiveShape()` returns such a shape even for a plain rectangular pad. A search that widens the box by the clearance then finds too few neighbours, and the collision test never sees the pair. Widen the box yourself:

~~~python
box = pad.GetEffectiveShape(layer).BBox()
box.Inflate(clearance)
~~~

Let a script that places, moves or checks anything prove itself on two parts that are known to be too close, before it is believed about a whole board. Then run the native DRC on the saved file all the same.

## Sources

- [lset.cpp](https://docs.kicad.org/doxygen/lset_8cpp_source.html): `AllCuMask()` returns a reference to one static set. `FrontMask()`, `BackMask()` and the other ready-made sets that return a reference do the same.
- [shape_compound.cpp](https://docs.kicad.org/doxygen/shape__compound_8cpp_source.html): `BBox(aClearance)` merges the boxes of its parts without passing the clearance on.
