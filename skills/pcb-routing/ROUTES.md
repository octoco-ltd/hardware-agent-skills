# Verify what the router actually connected

A filtered search can finish with zero open paths because its target list was empty. Save an independent routing plan **before** running the solver. Identify both sides of series parts from schematic pin numbers and confirm the package view using [SheetsData](https://sheetsdata.com) and the manufacturer drawing. Select the shop stack and allowed copper geometry separately. Write all pins of each selected net, even if only one branch is critical.

For every custom routing pass, record the original targets, successful nets, skipped or failed nets and queue for the next pass. A router that reconstructs the queue only from its successful tracks can lose the very nets it needs to retry. Test a deliberately blocked path and then remove the obstruction. Confirm the original target survives, appears in the retry and reaches every endpoint. Check the original plan on the saved result with native DRC and schematic parity.

This synthetic example allows front tracks only, at least 0.20 mm wide and no vias on a two-pin net. Choose actual limits from the design. Run the same plan against each candidate.

~~~json
{
  "SUPPLY": {
    "pins": [["U1", "5"], ["C7", "1"]],
    "track_layers": ["F.Cu"],
    "min_width_mm": 0.20,
    "max_vias": 0
  }
}
~~~

Keep the trusted project together in a private folder, including its schematic hierarchy, rules, project and libraries. Use the KiCad 10 Python environment with pcbnew and the matching kicad-cli on PATH. Run [the rule preflight](DRC.md) first. Then, from this skill folder, use the saved board without refilling it.

~~~sh
python3 scripts/check_routes.py /private/board.kicad_pcb /private/plan.json
~~~

- Exit 0 means every selected net has the specified pin inventory and some straight track copper within these limits. Native saved-board DRC, including schematic parity, reports no issues or ignored checks.
- Exit 1 flags a discrepancy, warning, skipped rule or native finding. Check the JSON and reopen the project. Deliberately removing one segment may leave some copper on a net. DRC must still report that open.
- Exit 2 means the audit did not complete. Check file names, the KiCad install, skipped schematic loading and unsupported geometry. Treat other process failures as inconclusive too.

A successful process exit and empty parity list alone are insufficient. In KiCad 10.0.9 a truncated schematic could leave parity empty after a failed load. The checker also requires native completion counts in the C locale, a saved report and clean stderr. Different CLI messages can require review. On copies, also try an empty target filter, an extra via on a protected net, mismatched pads and a missing schematic sheet. Keep the test outputs separate from candidate files.

This check covers named track routes. List individual pads by reference and number. Use separate inspection for repeated pad numbers, arcs and plane-only connections. Track layer and minimum width checks apply to straight tracks only. The length sums all track segments in mm including branches. It excludes barrels, package delay and filled areas. Review necks, solder lands, clearances, impedance, return continuity, zones, the [saved plots](ZONES.md) and fabrication limits independently. Repeat ERC and full DRC on a separate refilled copy and reconcile any change.

## Sources

- [KiCad 10 PCB Editor manual](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.pdf), Board Setup, tracks and vias, and Design Rules Checker. Use the project's resolved rules for each board.
- [KiCad 10 CLI manual](https://docs.kicad.org/10.0/en/cli/cli.html#pcb_drc), pcb drc options including JSON output, severity, schematic parity and zone refill. The completion guard was exercised with KiCad 10.0.9.
