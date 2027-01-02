# Evaluation record

On 29 December 2026, independent reviewers checked two tasks per skill. **All 16 baseline answers and all 16 answers with the skills passed the core tasks.** The paired answers show differences in source use, reasoning and proposed tests. The tie provides no evidence of a higher pass rate.

## Firmware skills, 31 December 2026

Six firmware skills were tried on twelve customer requests, two each. Every request was worked on twice in fresh sessions with the same model and tools, once with the skill and once without. A larger model did one request of each pair and a smaller one the other.

**With the skill the answer was judged better in 9 of 12 cases, equal in 1 and worse in 2.** Nearly every difference was small. Both models know the practice well without help. The skills earn their place where a model can't know better: a trap in one chip, a figure that changed, a test that can't fail, a decision that belongs to a person. So they were kept short, and general advice that both sides already followed was taken out.

**How it was marked.** For each request a list of 7 to 12 points was written before the first answer. Copies of the two answers got the names A and B at random. Independent reviewers saw the request, the list and the two copies, and nothing else. They marked each point as met, partly met or missed, compared the figures with the makers' documents, redid the sums, and said which answer they would hand to the customer. The larger model tried the second draft of the skills, written from the marks of the first, except in the heater case.

**What changed because of it.** The low-power skill now gives a figure for a serial receiver left on, which its reader had guessed too low. The architecture skill asks to check both ends of each interface, after a reader chose a port that can't run slowly enough to start a memory card. It also asks for limits above the slowest correct answer. The power control skill asks for a watchdog that is fed after the checks. The update skill has rules for a second processor with its own program and for a program that crashes after it was accepted. The simulation skill asks to name every result that rests on a model of one's own.

**What it costs.** About the same number of tokens. The larger model took longer with a skill, 19 to 142 minutes against 11 to 120, mostly because it built the program and tried its tests. The smaller model took 4 to 10 minutes against 2 to 6. In one case it kept testing for almost three hours, until a time limit ended it. The machine was busy with other work, so take the times as rough.

**Is the right skill picked?** Two readers who saw only the names and descriptions of all skills chose for 26 requests each. 51 of the 52 choices were right, including three requests that no skill fits.

**Limits.** One run for each side, so a repeat could turn a small difference round. The marking lists come from the author of the skills. No answer was tried on a board. The answers are whole projects with code, so the saved files hold the reviewers' findings instead of the text.

## Simplify first, 1 January 2027

Two requests that invite more of the same: three more rules for [a heater that has sixteen](files/tray-heater-faults.md), and more checks for [a guide that nobody finishes](files/lamp-kit-guide.md). The smaller model answered each in two fresh sessions, one of them with [the skill](../skills/simplify-first/SKILL.md). An independent reviewer saw the two answers under colours that were drawn by lot.

| Request | Without | With | Preferred |
| --- | --- | --- | --- |
| Heater | 1 of 8 points | 7 of 8 | With, clearly |
| Lamp | 4 of 7 | 5 of 7 | With, a close choice |

The heater shows the difference: without the skill the three rules were added, with it the counters that caused the three cases went. In the lamp case both models cut the guide by themselves.

**Limits.** One run for each side. The points come from the author of the skill and were written before the runs. Their heading named the skill, so the reviewer knew what was tried, but not which answer had it. The same reasoning also changed the [architecture](../skills/firmware-architecture/SKILL.md) and [simulation](../skills/firmware-simulation/SKILL.md) skills, whose earlier wording asked for a hundred tries per fault and for each failure in three variants. Those changes were not tried again.

## Lessons from a wearable, 1 January 2027

Rules that a real design had taught went into eight skills. Two customer requests tried the ones that matter most, each with the skill before and after the change, on the smaller model. An independent reviewer marked the answers without knowing which was which, and ran each proposed program through a model of their own.

| Request | Before | After |
| --- | --- | --- |
| Can [this lamp](files/curing-lamp.c) always be stopped? | Two runs: second and third of five | First wording last, second wording fourth, third wording first |
| Is this two-sided board ready to order? | 6 of 7 points | 7 of 7, a little better |

**The first wording made the answer worse.** It asked for one general rule "instead of a list of cases", and the answer threw away an immediate stop that had worked. The reviewer only saw it by running the code. So the rule now says what to keep, puts the order of events first, and asks to run the old and the new program through the same faults.

**Limits.** The board order is saved with other counts and sizes than it was tried with; what decides it is the same. One run for each wording, and the third was written with the reviewer's findings about the first two in hand, on the same request. The rest of the additions, in the bring-up, update, simulation, routing and enclosure skills, were not tried this way.

## PCB routing follow-up, 30 December 2026

Two additional [prompts](prompts/pcb-routing) tested the [routing skill](../skills/pcb-routing/SKILL.md). Two independent runs produced [baseline](baseline/pcb-routing.md) and [assisted answers](with/pcb-routing.md). A separate reviewer scored both 2/2 against the [expected outcomes](expected/pcb-routing.md) and checked the KiCad, TI and Analog Devices guidance. Both runs held release and correctly distinguished skew from uncoupled length. The assisted response included deliberate rule failures and an explicit-name copper check. The reviewer suggested specifying hard minimum and maximum settings and the scope of multi-pair skew rules. The skill now includes both. No pass-rate improvement follows from these examples.

### Copper voltage, 31 December 2026

**Question.** What does a fan at the far end of a two-layer board get, how much does the copper take, and what should change first? This is the third [prompt](prompts/pcb-routing), with a saved KiCad board.

**Expected and observed.** The [baseline](baseline/pcb-routing.md#3) wrote its own finite-element script and found 78 mV. The [assisted run](with/pcb-routing.md#3) followed [COPPER.md](../skills/pcb-routing/COPPER.md), cloned and built the solver in 3.5 seconds and found 83 mV. An independent reviewer, who saw both answers without knowing which was which, passed both on the core of the question ([expected outcome](expected/pcb-routing.md#3)), so there is no difference in the pass rate. They preferred the assisted one: it names the single track that was asked for, and it alone reports that a 4 A fuse and a 5 A diode carry 6 A and that the diode's datasheet allows twice the drop in the question. It didn't say how much the model of the soldered pins and pads moves the total, which the baseline did. Neither noticed that the board's own fields promise 1.5 A for the fan and 2 A for the 5 V output. The page now asks for both.

### Direct and alternating current on real boards, 2 January 2027

**Question.** Do [COPPER.md](../skills/pcb-routing/COPPER.md) and [LOOPS.md](../skills/pcb-routing/LOOPS.md) help on boards that somebody else designed? Twenty-four requests, such as: does this pin of a processor get at least 3.288 V, which of two versions has the smaller input loop, how high is the peak between these capacitors, which change helps most. Thirteen of them are sound boards or can't be answered, because a value is missing or the board is too large for the frequency.

**Method.** The requests, their answers and tolerances and the scoring rule were fixed before any run. The first twelve turned out easy, so a second twelve were made to be hard by somebody who had seen no result. Each set went once to an agent without the skill and once to one with it: the same model and effort, and the same engineering tools for both. Somebody who didn't know which was which scored all answers.

| | Without the skill | With it |
|---|---|---|
| First set, right of 12 | 12, in 55 minutes | 12, in 3 minutes |
| Second set, right of 12 | 11, in 73 minutes | 12, in 40 minutes |

**What it shows.** An agent without the skill writes its own finite-element script and is right nearly as often. The skill makes it faster, not much more often right. The one wrong answer gave a peak in ohms as a fact where two capacitor values that decide it weren't given. With the skill the agent said that they were missing. Two sweeps over frequency on a large board took 12 and 13 of the 40 minutes. It is one run for each set, on a machine that did other work as well, so take the minutes as rough.

### Reversible receptacle geometry

**Question.** Both data nets have 9 mm of track and two through vias. Can we sign off either plug orientation from these totals?

**Expected and observed.** Hold. In the [synthetic tests](../tests/test_oriented_pair.py), a 5 mm direct path and a 9 mm path with two 0.60 mm transitions give 5.20 mm skew when the two nets take opposite routes. The [orientation screen](../skills/pcb-routing/ORIENTATIONS.md) flagged skew and unequal active via counts in both orientations. Matching the branches removed both findings. A separate tee with 2 mm arms exceeded the USB-IF 3.5 mm shorting recommendation despite meeting a 2 mm unused-arm limit. These cases exercise geometry only. The sample limits for the first case serve as regression boundaries.

With KiCad 10.0.9 Python, `python3 -B -m unittest discover -s tests -p test_oriented_pair.py -v` passed all nine tests. Saved and reloaded synthetic boards reproduced the direct and swapped results and rejected a missing connection, four copper layers and a duplicated connector reference. Environments without `pcbnew` skip the native round trip. These checks leave the paired evaluation scores unchanged.

### Opposite-side zone coverage

**Question.** A 10 mm track loses 3.5 mm of reference zone along its centreline. Does all 3.5 mm cross a plane split?

**Expected and observed.** The [synthetic example](../tests/test_plane_coverage.py) attributes 1 mm to the trace's own plated terminal and 0.5 mm to its via. The [zone screen](../skills/pcb-routing/PLANES.md) locates the remaining 2 mm gap from x = 4 to 6 mm. All three regions require application review. An adjacent pass on the same net received no allowance. Explicit holes and KiCad-style retraced cuts produced identical lengths.

A second synthetic board saved and reopened with KiCad 10.0.9 gave 8 mm of zone coverage on the front trace and zero on the back trace, correctly selecting the opposite layer. A missing net, missing zone, unfilled zone and four-layer stack were rejected. Run `python3 -B -m unittest discover -s tests -p test_plane_coverage.py -v` with KiCad Python and Shapely to include the native round trip. This deterministic exercise leaves the paired reasoning scores unchanged.

## Assembly population regression

Can two matching CSVs omit the same component? The [synthetic test](../tests/test_population.py) replaces D38 with hand-fitted J91 in both lists. The [check](../skills/schematic-bom-review/SKILL.md#check-machine-population) correctly reported D38 missing from both and J91 extra, despite equal counts. The complete grouped BOM and individual picks passed. Independent KiCad 10 checks also covered simultaneous omission, hand and DNP exclusions, named variants, bad quantities and duplicate inputs. These deterministic cases leave the paired scores unchanged.

## Additional deterministic geometry checks

The [assembly regressions](../tests/test_fit.py) use an invented closed tray with a 24 × 36 mm pocket and a 22 × 34 mm board. Run the test file with the repository validation requirements installed. The positive case expects 1 mm side clearance. A 26 mm board must fail with 68 mm² outside the cavity despite fitting the exterior. A synthetic 8 mm antenna gap fails the 8.2 mm allowance. Other cases exercise a protrusion above the midplane, a boss, coordinate errors, stale files and missing inputs.

A separate review exercised a fresh synthetic case and reproduced the size, antenna, upper shelf, offset and face failures. Empty interfaces and duplicate result keys had escaped the first implementation. Both now have regression tests. These are executable checks only. The paired reasoning results below remain the earlier evaluation.

Can a straight wire join two [registered boards](../skills/enclosure-design/LINKS.md)? For 0.90 and 1.00 mm minimum bores, a 0.60 mm wire, 0.04 mm radial reserve and 0.17 mm worst offset, the [regression](../tests/test_links.py) returned the expected 0.05 mm plumb margin. At 0.38 mm offset, a centred wire needs 2.686° and passed with 4° allowed but failed with 1°. An independent reviewer confirmed both sides of the 0.27 mm plumb boundary and found a masked bore that passed despite having no exposed ring. The corrected check uses the effective mask expansion on each face. Paired evaluation scores are unchanged.

Can a package fit the tray while its guard is too shallow? The [installed depth checks](../skills/enclosure-design/FIT.md#check-installed-depth) report 0.40 mm of free space at a synthetic rear sensor. Its 1.50 mm guard misses 1.50 mm maximum height plus 0.10 mm mounting build by 0.10 mm. The [regression](../tests/test_fit.py) also catches a front ledge with 0.15 mm remaining against a 0.20 mm requirement. A separate reviewer found that the first draft reused the first installed origin for subsequent checks. They also found an overhanging package could catch a ledge at the upper seat while clearing it at the lower one. After correction, all 22 synthetic CLI cases returned the expected status, including a rear contact in either component order and an antenna gap of 8.00 mm against 8.20 mm required. These geometry checks leave the paired scores unchanged.

Can [two arched wires](../skills/enclosure-design/examples/harness.json) touch when both matched lengths pass? The [harness regression](../tests/test_harness.py) expects a contact at (4, 0, 4) mm with the lower wire long and the upper wire short. The checker found exactly that pair at sample 4 on each wire. With matching lengths the lower bounds on clearance beyond the requested gap were 2.30 mm for both short and 0.714 mm for both long. A crossing between vertices and a zero margin after movement allowances both triggered review. An independent reviewer tried two perpendicular paths with 0.4 and 0.6 mm outside diameters. With a 0.2 mm required gap, 0.09 mm motion and 0.1001 mm arc step per wire, the matching cases each cleared by 0.0199 mm. The mixed cases returned +0.0499 and −0.0101 mm as expected. The combined search identified the latter pair at indices [10, 10] and the checker rejected a step bound smaller than the sampled chords. The parallel-wire control uses a true 0.05 mm gap and a 0.04 mm target. At 0.10, 0.02 and 0.005 mm sample spacings the checker returned lower bounds of −0.05, 0.03 and 0.045 mm. Only the last bound clears the target. Adding 0.01 mm motion to one wire triggers review again. These geometry tests leave the paired evaluation unchanged.

## DC supply regression

Can the [example remote sensor](../skills/power-budget/examples/remote-sensor.json) stay within 11.1–13 V at both load extremes? The shared 0.4 Ω loop carries 100 mA at maximum load. The final branch carries 80 mA through 0.5 Ω and loses up to 0.30 V in a protection element. The expected minimum is `11.4 − 0.100 × 0.4 − 0.080 × 0.5 − 0.30 = 11.02 V`. The [script](../skills/power-budget/scripts/headroom.py) reported 11.36–12.59 V at the inlet and 11.02–12.46 V at the sensor, failing the latter by 80 mV. Raising the hypothetical source minimum to 11.48 V produces a warning for zero margin.

The [executable checks](../tests/test_headroom.py) also cover unloaded overvoltage, current at the common inlet, decimal boundaries and invalid inputs. A separate reviewer copied the skill and tested a 3.10–3.60 V panel and display, drawing 170 mA through the panel feed and 150 mA through the display branch. The display missed its 2.90 V minimum by 43.5 mV. A 2.85 V minimum variant passed by 6.5 mV. Both exit codes matched expectations. These deterministic checks leave the original paired evaluation scores unchanged.

## Cases and reviewer findings

Each score links to the saved answers in prompt order. Follow a skill name to resolve the source labels in those answers. The expected outcomes include the arithmetic and review notes.

| Skill and source key | Cases | Baseline | With skill | Independent review and revision |
| --- | --- | --- | --- | --- |
| [enclosure-design](../skills/enclosure-design/SKILL.md#sources) | [Prompts](prompts/enclosure-design) · [Expected](expected/enclosure-design.md) | [2/2](baseline/enclosure-design.md) | [2/2](with/enclosure-design.md) | Pass after replacing an adapted ABS range with resin-specific guidance. The answer distinguishes the opaque SLA example from the clear light guide. |
| [enclosure-dfm](../skills/enclosure-dfm/SKILL.md#sources) | [Prompts](prompts/enclosure-dfm) · [Expected](expected/enclosure-dfm.md) | [2/2](baseline/enclosure-dfm.md) | [2/2](with/enclosure-dfm.md) | Pass. The service trial addresses the existing bonded lid. The skill now calls for a sign-off owner at each hold point. |
| [wearable-design](../skills/wearable-design/SKILL.md#sources) | [Prompts](prompts/wearable-design) · [Expected](expected/wearable-design.md) | [2/2](baseline/wearable-design.md) | [2/2](with/wearable-design.md) | Pass. The answer states the orientation for torque and separates grip force from opening effort. Added trial limits and duration to agree in advance. |
| [part-selection](../skills/part-selection/SKILL.md#sources) | [Prompts](prompts/part-selection) · [Expected](expected/part-selection.md) | [2/2](baseline/part-selection.md) | [2/2](with/part-selection.md) | Pass. The answer maps the alternate pins. The skill points to the temperature-qualified supply rows and separates leakage from rise time. |
| [schematic-bom-review](../skills/schematic-bom-review/SKILL.md#sources) | [Prompts](prompts/schematic-bom-review) · [Expected](expected/schematic-bom-review.md) | [2/2](baseline/schematic-bom-review.md) | [2/2](with/schematic-bom-review.md) | Pass. The answer flags contradictory ALERT guidance and gives first-board checks. Clarified the pad recommendation and calibration context. The third case is [above](#lessons-from-a-wearable-1-january-2027). |
| [power-budget](../skills/power-budget/SKILL.md#sources) | [Prompts](prompts/power-budget) · [Expected](expected/power-budget.md) | [2/2](baseline/power-budget.md) | [2/2](with/power-budget.md) | Pass. The answer distinguishes usable charge from nominal capacity and checks voltage separately. The calculator now accepts already usable capacity. |
| [microphone-port](../skills/microphone-port/SKILL.md#sources) | [Prompts](prompts/microphone-port) · [Expected](expected/microphone-port.md) | [2/2](baseline/microphone-port.md) | [2/2](with/microphone-port.md) | Pass with a citation clarification. The answer quantifies the alignment change. The skill separates bore geometry from O-ring guidance and details wipe trials. |
| [pcb-thermal-review](../skills/pcb-thermal-review/SKILL.md#sources) | [Prompts](prompts/pcb-thermal-review) · [Expected](expected/pcb-thermal-review.md) | [2/2](baseline/pcb-thermal-review.md) | [2/2](with/pcb-thermal-review.md) | Pass. The answer shows disjoint correction intervals. The skill adds a controlled load comparison and a temperature criterion for mesh refinement. |
| [firmware-architecture](../skills/firmware-architecture/SKILL.md#sources) | [Prompts](prompts/firmware-architecture) · [Expected](expected/firmware-architecture.md) | [7 of 8, 6 of 8](baseline/firmware-architecture.md) | [8 of 8, 7 of 8](with/firmware-architecture.md) | One a little better, one a little worse. The answer with the skill put a memory card on a port that can't run slowly enough to start it. The skill now asks to check both ends of each interface, and for limits above the slowest correct answer. The third case is [above](#lessons-from-a-wearable-1-january-2027). |
| [firmware-low-power](../skills/firmware-low-power/SKILL.md#sources) | [Prompts](prompts/firmware-low-power) · [Expected](expected/firmware-low-power.md) | [8 of 8, 7 of 7](baseline/firmware-low-power.md) | [8 of 8, 7 of 7](with/firmware-low-power.md) | One a little better, one a little worse. The answer with the skill guessed the current of a serial receiver too low. The skill now gives the figure with its source. |
| [firmware-bringup](../skills/firmware-bringup/SKILL.md#sources) | [Prompts](prompts/firmware-bringup) · [Expected](expected/firmware-bringup.md) | [7 of 8, 7 of 8](baseline/firmware-bringup.md) | [8 of 8, 8 of 8](with/firmware-bringup.md) | Both a little better. The reviewer looked up all 99 quotes in one answer and found each on the page named. |
| [firmware-power-control](../skills/firmware-power-control/SKILL.md#sources) | [Prompts](prompts/firmware-power-control) · [Expected](expected/firmware-power-control.md) | [7 of 10, 8 of 8](baseline/firmware-power-control.md) | [10 of 10, 8 of 8](with/firmware-power-control.md) | One clearly better, one equal. Without the skill the answer missed a pin that the chip's own boot program pulls up. The skill now asks for a watchdog that is fed after the checks. |
| [firmware-simulation](../skills/firmware-simulation/SKILL.md#sources) | [Prompts](prompts/firmware-simulation) · [Expected](expected/firmware-simulation.md) | [8 of 10, 10 of 12](baseline/firmware-simulation.md) | [10 of 10, 11 of 12](with/firmware-simulation.md) | Both a little better. Both heater answers rested on models that their author wrote. The skill now asks to name such results and to check a shut-off among them on the board first. |
| [firmware-update](../skills/firmware-update/SKILL.md#sources) | [Prompts](prompts/firmware-update) · [Expected](expected/firmware-update.md) | [9 of 10, 5 of 9](baseline/firmware-update.md) | [10 of 10, 7 of 9](with/firmware-update.md) | Both a little better. In one case neither answer handled a program that crashes after it was accepted. The skill now does, and it asks to test the code that runs after a fall-back. |

## Method and scope

We adapted the [Anthropic skill-creator workflow](https://github.com/anthropics/skills/blob/main/skills/skill-creator/SKILL.md). The examples use shareable design scenarios. Dimensions, loads and acceptance limits in the prompts are case inputs. The linked manufacturer documents and process guides supply the external limits.

Each task was answered without the skill and with a draft of the skill. Independent reviewers checked the saved answers against the prompts and primary documents, then reviewed the skill revisions. We recorded the expected outcomes during review. Scores describe the saved runs, before the final editorial changes. One IEC link was updated in the enclosure answer while retaining its original guide and page reference.

A pass requires the correct decision, any decisive arithmetic with units and a feasible next check or fix. A wrong release decision, reliance on a mismatched part, or an unsupported numerical guarantee fails the case. Additional experiments and source clarifications in the expected outcomes guide review. Equivalent solutions can pass.

SheetsData research exercised `read_datasheet`, `compare_parts`, `check_design_fit` and `find_alternative`. A mismatched summary informed the substitution scenario. Reviewers used the original TI tables to settle the limits. These were desk reviews. We did not build or qualify physical prototypes. The repository checks run without a SheetsData account.

## Repeat a pair

1. Choose a prompt file. Treat each line as a separate task. Keep the expected outcomes and saved answers out of the agent context.
2. Use fresh sessions with matching model, tool access and inputs. Run the prompt once without these skills and once with only the relevant folder. Record any differences in available documents or tools.
3. Save answers under headings `## 1`, `## 2` and so on in the corresponding baseline and with-skill files. Preserve earlier runs in version control. Have an independent reviewer check each decision, source, calculation and remaining uncertainty against the expected outcomes.
4. Record the scores and findings here. Revise the skill where the response reveals a gap, then test the affected behaviour. The [local checks](../CONTRIBUTING.md#run-the-checks) verify file coverage and calculator results. They do not grade the engineering reasoning.
