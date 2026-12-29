# Evaluation record

On 29 December 2026, independent reviewers checked two tasks per skill. **All 16 baseline answers and all 16 answers with the skills passed the core tasks.** The paired answers show differences in source use, reasoning and proposed tests. The tie provides no evidence of a higher pass rate.

## Cases and reviewer findings

Each score links to the saved answers in prompt order. Follow a skill name to resolve the source labels in those answers. The expected outcomes include the arithmetic and review notes.

| Skill and source key | Cases | Baseline | With skill | Independent review and revision |
| --- | --- | --- | --- | --- |
| [enclosure-design](../skills/enclosure-design/SKILL.md#sources) | [Prompts](prompts/enclosure-design) · [Expected](expected/enclosure-design.md) | [2/2](baseline/enclosure-design.md) | [2/2](with/enclosure-design.md) | Pass after replacing an adapted ABS range with resin-specific guidance. The answer distinguishes the opaque SLA example from the clear light guide. |
| [enclosure-dfm](../skills/enclosure-dfm/SKILL.md#sources) | [Prompts](prompts/enclosure-dfm) · [Expected](expected/enclosure-dfm.md) | [2/2](baseline/enclosure-dfm.md) | [2/2](with/enclosure-dfm.md) | Pass. The service trial addresses the existing bonded lid. The skill now calls for a sign-off owner at each hold point. |
| [wearable-design](../skills/wearable-design/SKILL.md#sources) | [Prompts](prompts/wearable-design) · [Expected](expected/wearable-design.md) | [2/2](baseline/wearable-design.md) | [2/2](with/wearable-design.md) | Pass. The answer states the orientation for torque and separates grip force from opening effort. Added trial limits and duration to agree in advance. |
| [part-selection](../skills/part-selection/SKILL.md#sources) | [Prompts](prompts/part-selection) · [Expected](expected/part-selection.md) | [2/2](baseline/part-selection.md) | [2/2](with/part-selection.md) | Pass. The answer maps the alternate pins. The skill points to the temperature-qualified supply rows and separates leakage from rise time. |
| [schematic-bom-review](../skills/schematic-bom-review/SKILL.md#sources) | [Prompts](prompts/schematic-bom-review) · [Expected](expected/schematic-bom-review.md) | [2/2](baseline/schematic-bom-review.md) | [2/2](with/schematic-bom-review.md) | Pass. The answer flags contradictory ALERT guidance and gives first-board checks. Clarified the pad recommendation and calibration context. |
| [power-budget](../skills/power-budget/SKILL.md#sources) | [Prompts](prompts/power-budget) · [Expected](expected/power-budget.md) | [2/2](baseline/power-budget.md) | [2/2](with/power-budget.md) | Pass. The answer distinguishes usable charge from nominal capacity and checks voltage separately. The calculator now accepts already usable capacity. |
| [microphone-port](../skills/microphone-port/SKILL.md#sources) | [Prompts](prompts/microphone-port) · [Expected](expected/microphone-port.md) | [2/2](baseline/microphone-port.md) | [2/2](with/microphone-port.md) | Pass with a citation clarification. The answer quantifies the alignment change. The skill separates bore geometry from O-ring guidance and details wipe trials. |
| [pcb-thermal-review](../skills/pcb-thermal-review/SKILL.md#sources) | [Prompts](prompts/pcb-thermal-review) · [Expected](expected/pcb-thermal-review.md) | [2/2](baseline/pcb-thermal-review.md) | [2/2](with/pcb-thermal-review.md) | Pass. The answer shows disjoint correction intervals. The skill adds a controlled load comparison and a temperature criterion for mesh refinement. |

## Method and scope

We adapted the [Anthropic skill-creator workflow](https://github.com/anthropics/skills/blob/main/skills/skill-creator/SKILL.md). The examples use shareable design scenarios. Dimensions, loads and acceptance limits in the prompts are case inputs. The linked manufacturer documents and process guides supply the external limits.

Each task was answered without the skill and with a draft of the skill. Independent reviewers checked the saved answers against the prompts and primary documents, then reviewed the skill revisions. We recorded the expected outcomes during review. Scores describe the saved runs, before the final editorial changes. One IEC link was updated in the enclosure answer while retaining its original guide and page reference.

A pass requires the correct decision, any decisive arithmetic with units and a feasible next check or fix. A wrong release decision, reliance on a mismatched part, or an unsupported numerical guarantee fails the case. Additional experiments and source clarifications in the expected outcomes guide review. Equivalent solutions can pass.

SheetsData research exercised `read_datasheet`, `compare_parts`, `check_design_fit` and `find_alternative`. A mismatched summary informed the substitution scenario. Reviewers used the original TI tables to settle the limits. These were desk reviews. We did not build or qualify physical prototypes. The repository checks run without a SheetsData account.

## Repeat a pair

1. Choose a prompt file. Treat each line as a separate task. Keep the expected outcomes and saved answers out of the agent context.
2. Use fresh sessions with matching model, tool access and inputs. Run the prompt once without these skills and once with only the relevant folder. Record any differences in available documents or tools.
3. Save answers under headings `## 1` and `## 2` in the corresponding baseline and with-skill files. Preserve earlier runs in version control. Have an independent reviewer check each decision, source, calculation and remaining uncertainty against the expected outcomes.
4. Record the scores and findings here. Revise the skill where the response reveals a gap, then test the affected behaviour. The [local checks](../CONTRIBUTING.md#run-the-checks) verify file coverage and calculator results. They do not grade the engineering reasoning.
