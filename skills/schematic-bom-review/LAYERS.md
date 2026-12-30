# Choose the smallest practical board stack

Use the same board function, outline, antenna exclusion, supported drills, trace and space rules, component population and production quantity for each comparison. Record each change. Keep separate logs for unlike options. A successful routing run is evidence of feasibility under that run's constraints. An unfinished search cannot prove a lower layer count is impossible.

1. **Get component constraints first.** With an authorized [SheetsData connection](https://sheetsdata.com/help), query `check_bom` with quantities for the actual fitted variant. Use `read_datasheet` to check exact packages, reference layouts, return paths, fan-out, impedance and module placement rules. Use `check_design_fit` for supported voltage, current and temperature conditions. Record manufacturer, ordering code, section, revision, date and unresolved data. Keep files and application data local. Where a result is missing, ambiguous, stale or from another part, verify against the manufacturer's document and record the gap. Distributor stock cannot tell you which PCB stack will work.
2. **Try two layers first.** Place charge and converter loops, radio and critical pairs before slow nets. Keep local bypasses beside supply pads. Protect return paths and assembly access. Revisit orientation, connector order, permitted pin assignments and placement before adding layers. Confirm function after any reassignment. Never exchange dedicated or safety-related signals just to satisfy the router.
3. **Escalate one step at a time.** Try four next when two leaves an unresolved constraint. Preserve reference planes and record return transitions, copper cutouts, signal lengths, stack and via geometry. Before selecting six or more, record at least two materially different lower-count attempts at each rung. A random-seed change alone is weak evidence. If a binding requirement rules out a stack, cite it as a separate exception and retain the hold until reviewed.
4. **Review the actual delivered trade-off.** Compare same-quantity fab quotes including thickness, setup, controlled impedance, vias, routing class, panel area, assembly sides and lead time. A four-layer standard stack can cost less than a two-layer board requiring unusual features. Document deviations from the fewest viable layers and why. Review measured link, noise, thermal and yield results separately.

## Optional record check

Run `python3 scripts/compare_layers.py study.json` from this folder. Include body, placement and fab rule revisions in the basis. Preserve the attempt logs named in evidence. This tool checks the record, it cannot inspect the logs or establish optimality. The two-attempt threshold is a review policy. It carries no physical guarantee.

```json
{
  "basis": "Synthetic sensor board B, same outline, through vias, standard rules, five units",
  "part_evidence": "Manufacturer module layout guide revision A, section 4. Stock check pending.",
  "trials": [
    {"layers":2,"change":"original placement","evidence":"a.log","verdict":"violations","opens":2},
    {"layers":2,"change":"reorient interface and break out clock first","evidence":"b.log","verdict":"violations","drc_errors":1},
    {"layers":4,"change":"dedicated reference","evidence":"c.log","verdict":"routed",
     "opens":0,"shorts":0,"drc_errors":0,"parity_errors":0,"erc_errors":0,
     "returns":"pass","impedance":"unknown","assembly":"pass","thermal":"pass","fabrication":"pass"}
  ]
}
```

This example returns HOLD until impedance is reviewed. Use `open` for an incomplete run, `violations` for documented nonzero counts and `routed` only with all five zero counts. Rate each product review `pass`, `fail` or `unknown`. Exit 0 means a candidate is ready for human comparison, 1 means hold and 2 means invalid input. No outcome releases a board.
