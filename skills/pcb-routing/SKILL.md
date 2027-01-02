---
name: pcb-routing
description: "Set up and audit KiCad placement, net classes, planes, differential pairs and custom or interactive routing. Use for autorouter tuning, route comparison, layer-count decisions and final copper verification."
---

# Plan the copper before running the router

Start with the board revision, fitted schematic, package codes, mechanical interfaces and proposed fabricator. Write down which evidence is missing. A fully connected layout can still fail a pair, plane, assembly or power requirement.

Use [the trade-off review](TRADEOFFS.md) before changing placement, adding layers or rejecting a routed candidate over a guideline. Separate applicable requirements from recommendations and local preferences. Keep the failure mechanism, margin, consequence, likelihood and verification with the original warning.

## 1. Make a constraint table

Use [SheetsData](https://sheetsdata.com) to look up the exact package and interface revisions. Use read_datasheet for pin maps, recommended layout, switching loop and keepout drawings. Check the figures and footnotes, especially hatched areas and views from underneath. Use check_design_fit for operating limits where applicable. Verify extracted numbers against manufacturer pages. If unavailable, use the original drawings and keep missing facts open.

For each critical path record both endpoints, intervening components, **all actual net names**, driver edge rate, peak or transient current, required reference, layers, allowed width and gap ranges, impedance, skew or delay, uncoupled allowance, via restrictions, isolation and an acceptance test. Give each limit its unit, source, page and status. Separate geometry experiments from approved limits. Ask the shop for the finished copper and dielectric tolerances, impedance calculation, layer order, drill and annular ring rules, mask and panel limits. A fabrication minimum alone cannot set signal impedance. [KiCad] [TI]

## 2. Check placement and returns first

- Orient connectors, mounting hardware, modules, antennas, light and sound apertures from their mating views. Check real swept access and the printable cavity. Reserve pad, body, tool and test fixture space even where a library courtyard is missing. Map every drawing exclusion to the applicable layers.
- Position the regulator, switching loop and local bypass first, following that device's reference layout. Check both current paths including the return. Keep switching copper compact and away from sense, touch and microphone supplies. Place series parts according to the actual termination topology.
- Group analogue, digital and power circuits so return currents stay local. Use a continuous appropriate reference under fast routes. A label such as AGND does not establish a need for a plane split. Respect actual galvanic isolation and the converter manufacturer's grounding instructions. Locate reference transitions deliberately. Check outgoing and return vias together. [ADI] [TI]
- Inspect the escape for each pair together, including series parts, polarity, opposing pin order and the destination. Reserve a continuous corridor and symmetric transitions. Test a rotation, legal pin swap or alternate part location before adding layers. [Pairs]

## 3. Configure KiCad and prove rules operate

In KiCad 10 use Board Setup to enter the physical stack, constraint floors and approved track and via sizes. Assign explicit net classes and check the resolved assignment on each endpoint. Set widths, pair gaps, via sizes and per-layer tuning profiles from the table. Add custom constraints for the hard limits. A preferred routing size alone is insufficient. Save the project and its custom rules with the board. [KiCad]

- Name pairs with a common base and compatible + and − or P and N suffixes in the schematic. For example, USB_P and USB_N. Arbitrary DP and DM names can defeat pair recognition. Check **each side** of series resistors and connector breaks. Distinguish a bridged speaker output from a controlled-impedance pair. [KiCad]
- Use the rule editor to check syntax, selectors and precedence. Inspect rule resolution on actual copper. Set ordinary clearance separately. Use `track_width` and `diff_pair_gap` minimum and maximum values for enforced ranges. A preferred value alone only guides routing. Constrain `diff_pair_uncoupled` as well as skew where required. If one skew rule covers multiple pairs and the budget applies within each pair, specify `within_diff_pairs` to avoid comparing unrelated nets. Account for vias, propagation delay and the tuning profile. Report planar sums separately. [KiCad]
- Set zone net, layer, priority, clearance, necks, thermal connection, island removal and rule areas. Keep power returns continuous where required. Keep all specified copper out of antenna and connector exclusions, with only documented land exceptions. Refill, save and reopen before analyzing copper. [KiCad] [TI]
- On disposable copies, introduce one known violation per critical class. Try wrong width, illegal layer, prohibited via, overlong breakout and excess pair gap. Demand a finding on the intended pair or feature. An open, a short or a parser error is insufficient. A missed negative test blocks reliance on that rule. Discard the copies.

## 4. Combine manual work and automation

Route the constrained loops, pair escapes and shared clock corridors first. Use the differential pair tool and manual fanout where it gives better control. Inspect and lock reviewed sections, including the return path. Give the remaining nets to the router. KiCad's interactive autocompletion stays on the active layer. A separate multi-layer solver needs an explicit transfer of widths, forbidden areas, protected routes and other constraints. Compare its import with the actual project. [KiCad]

For a custom search, enforce every hard exclusion at real trace width, via annulus and clearance. Test an illegal diagonal corner and same-net via in a reserved area. Let congestion history discourage repeatedly contested paths. Include bend, barrel, layer, detour and return costs. Route pairs together or reserve and lock a reviewed pair. A scalar via penalty cannot guarantee electrical performance. PathFinder motivates the congestion heuristic in a different routing domain. Validate any adaptation on actual boards. [Router] [Pairs]

Two KiCad calls give wrong answers in silence to a script that places or checks parts. See [the traps and how to avoid them](SCRIPTING.md).

Compare at least two plausible settings or orders against a manual or locked critical path. Keep the design, process and time budget comparable. Record solver version, input hashes, cost weights, seed, order, grid, locks, iterations and termination reason. Where the stack and product constraints permit, try two layers first and four after placement retries. Explain any escalation using the same electrical criteria. Separate solver exhaustion from evidence of infeasibility.

Before the search, record the expected pins and track limits independently of the solver. [Compare saved routes to the plan](ROUTES.md). A zero conflict count on an empty or partial target list gives no coverage. Some custom solvers build the next pass from successful routes and silently drop failed nets. Carry every failed or skipped target forward until it is independently resolved. Reconcile all expected endpoints and run native DRC with schematic parity on the saved result.

## 5. Recheck the saved board

On two-layer layouts, [locate gaps in the opposite reference zone](PLANES.md). Separate travel at the signal’s own through connections from other uncovered spans. Review each in its electrical context. [TI] [Compare saved zone contours with every copper plot](ZONES.md). Run DRC both before and after a refill, then verify the exact saved revision used for export.

[Inspect ignored DRC rules and exclusions](DRC.md) before accepting a clean report. Repeat the board checks on a private copy with exclusions cleared and ignored rules visible.

Run ERC, DRC with zone refill and schematic parity in the installed KiCad version. Count opens, rule exceptions, unrecognized nets and missing source-backed limits. Compare every candidate on the same endpoints. Compare both legs of each local supply with the [same-face copper check](LOCAL.md). For supplies above about 1 A or with a tight minimum voltage, [calculate what the copper loses](COPPER.md) from the supply through every plane and via to the load and back. For switching loops, supply pins with fast load steps and clocks that cross a slot, [calculate what the loop costs](LOOPS.md). Identify the exact power and return pins and the capacitor value. Check the switching node, energy storage and output sense paths separately. Repeat with all loads connected and investigate any longer remote feed. For a reversible USB 2.0 receptacle, [trace both plug orientations](ORIENTATIONS.md) on the saved two-layer board. Check the full duplicate-pad links, unused arms, active vias and skew separately. [USB] [TI] Use the [pair screen](PAIR.md) on unbranched sections. Then inspect the longest discontinuities, via transitions, adjacent reference fills, ground continuity, switch loop and analogue isolation. Check the finished assembly including its connectors, cable and dock. Verify impedance and timing against the shop stack and interface specification. Plan receiver, emissions, rail and noise measurements.

Reject violations of hard requirements first. Compare surviving candidates by margins, fabrication cost, routing area, via count and repair effort. Report what changed, what got worse and why. Preserve negative controls, the chosen board and a short reproducible comparison. Never claim global optimality from a successful run.

## Sources

- [USB] USB Type-C Cable and Connector Specification, Release 2.5, March 2026, p. 76, Table 3-4 and note 1 on receptacle pins and duplicate-pad links.
- [KiCad] PCB Editor 10.0, Board Setup, tuning profiles, routing differential pairs, rule areas and custom rules, especially the constraint table for gap and uncoupled length.
- [TI] SPRAAR7J, high-speed layout guidance §§2.3–2.4 and 3, pp. 6–12 including §3.9 on matching via counts. Use the device-specific specification and stack for numerical limits.
- [ADI] MT-031, especially p. 16, converter and clock placement and partitioning.
- [Router] McMurchie and Ebeling, PathFinder, FPGA 1995, pp. 111–117, DOI 10.1145/201310.201328 (publisher metadata). Negotiated FPGA resource sharing.
- [Pairs] Yan, Wu, Ma and Wong, On the Escape Routing of Differential Pairs, ICCAD 2010, pp. 614–620, DOI 10.1109/ICCAD.2010.5654214 (publisher metadata). Pair constraints during escape routing.

[KiCad]: https://docs.kicad.org/10.0/en/pcbnew/pcbnew.pdf
[USB]: https://www.usb.org/document-library/usb-type-cr-cable-and-connector-specification-release-25
[TI]: https://www.ti.com/lit/an/spraar7j/spraar7j.pdf
[ADI]: https://www.analog.com/media/en/training-seminars/tutorials/MT-031.pdf
[Router]: https://api.crossref.org/works/10.1145/201310.201328
[Pairs]: https://api.crossref.org/works/10.1109/ICCAD.2010.5654214
