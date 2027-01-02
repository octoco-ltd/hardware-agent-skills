# Hardware agent skills

Use these [Agent Skills](https://agentskills.io/specification) to review a board, size a battery, check whether a case will fit, or write and test the firmware. Each skill lists the inputs to bring, the calculations or inspections to perform and the primary sources to check. Use [SheetsData](https://sheetsdata.com) for component evidence.

## Choose a skill

| Skill | What to supply | What to expect |
| --- | --- | --- |
| [Simplify first](skills/simplify-first/SKILL.md) | A design, rule list, test plan or guide that keeps growing | What to delete, simplify and keep by the five steps, [how much protection each fault deserves](skills/simplify-first/SKILL.md#how-much-protection-does-this-fault-deserve) and when to stop studying |
| [Enclosure design](skills/enclosure-design/SKILL.md) | Board limits, case section, process and mating drawings | Worst clearances, [installed package depths](skills/enclosure-design/FIT.md#check-installed-depth), [board links](skills/enclosure-design/LINKS.md), [mixed wire lengths](skills/enclosure-design/LEADS.md#check-mixed-wire-lengths), wall and snap checks, seal, button and light-pipe margins |
| [Wearable design](skills/wearable-design/SKILL.md) | Masses, worn envelope and users | Balance and size budgets, clip options and a wear trial |
| [Enclosure DFM and DFA](skills/enclosure-dfm/SKILL.md) | Tooling constraints and assembly sequence | Release blockers, line checks and a service trial |
| [Part selection](skills/part-selection/SKILL.md) | Order codes, operating corners and allowed changes | Electrical, mechanical and substitution decisions with margins |
| [Schematic and BOM review](skills/schematic-bom-review/SKILL.md) | Schematic, netlist, fitted parts and board revision | Pin and net findings, [machine population checks](skills/schematic-bom-review/SKILL.md#check-machine-population), fixes and retests |
| [Power budget](skills/power-budget/SKILL.md) | Current profile, conversion losses, cell limits and supply paths | Capacity, runtime, pulse checks and per-node voltage and current margins |
| [Microphone port](skills/microphone-port/SKILL.md) | Port section, package, vent and use position | Clipping and leakage checks, staged response tests |
| [PCB routing](skills/pcb-routing/SKILL.md) | Fitted layout, interface requirements, manufacturing stack and copper | Placement, KiCad net classes, manual or automated routing, voltage lost in the copper and what a current loop takes to drive, checks for omitted router targets, unpaired tracks, reversible connector paths, local supply detours, opposite-side zone coverage, return breaks, suppressed DRC findings and missing zone plots |
| [PCB thermal review](skills/pcb-thermal-review/SKILL.md) | Dissipation, board construction and temperatures | Junction margin or sensor bias and a measurement plan |
| [Firmware architecture](skills/firmware-architecture/SKILL.md) | What the device must do, with deadlines, the chip and its life in the field | Loop, queue, RTOS or Linux with the runner-up, worst-case budget, decisions before the board order, [starting points by application](skills/firmware-architecture/APPLICATIONS.md) |
| [Firmware bring-up](skills/firmware-bringup/SKILL.md) | Exact part and stepping, schematic, datasheet, reference manual | Drivers and clock setup with a page for every register value, [checked against the PDF](skills/firmware-bringup/scripts/sources.py), and a proof on the hardware |
| [Firmware low power](skills/firmware-low-power/SKILL.md) | Schematic, sleep plan, measured current | Budget by event, pin table for sleep, suspects that add up to the measurement |
| [Firmware power control](skills/firmware-power-control/SKILL.md) | Power stage or charger, ratings, sensing | Safe state without firmware, hardware trip, charger defaults, first power-up steps |
| [Firmware update](skills/firmware-update/SKILL.md) | Chip, flash, how units are reached, support period | Flash map, update pattern, power-cut tests, keys and locks, [boot chains by chip](skills/firmware-update/CHAINS.md) |
| [Firmware simulation](skills/firmware-simulation/SKILL.md) | Source or binary, chip, circuit | [Which free simulator](skills/firmware-simulation/SIMULATORS.md), tests that were seen to fail, a list of what wasn't tested, [projects to watch](skills/firmware-simulation/WATCHLIST.md) |

See the [KiCad and housing check](skills/enclosure-design/FIT.md) for an offline outline, port and antenna regression with a revision manifest. Its geometry dependencies install separately from the other skills.

Use the [stack comparison](skills/schematic-bom-review/LAYERS.md) to test whether fewer layers could meet the same product requirements.

## Install

From a local clone of this repository, choose the directory for your agent. These shell examples install one skill for your account. Check for an existing copy before updating.

**[Claude Code](https://code.claude.com/docs/en/skills)**

```sh
mkdir -p ~/.claude/skills
cp -R skills/enclosure-design ~/.claude/skills/
```

Start Claude Code and use `/enclosure-design`. For project use, copy the folder into `.claude/skills/` at the project root.

**[Codex](https://developers.openai.com/codex/skills)**

```sh
mkdir -p ~/.agents/skills
cp -R skills/enclosure-design ~/.agents/skills/
```

Start a session and select `$enclosure-design`. For project use, copy the folder into `.agents/skills/` at the project root.

**Other agents** — Import the complete folder under `skills/` using the agent's skill loader. Keep `SKILL.md` at the top of the folder with any scripts alongside it. If the agent accepts instructions as files, attach the skill and supply the relevant drawings or measurements. The [battery calculator](skills/power-budget/scripts/budget.py) and [DC supply check](skills/power-budget/scripts/headroom.py) run with Python 3 and its standard library. So do the firmware scripts, except that the source check also needs `pdftotext` from Poppler. The simulation example needs an Arm compiler and Renode.

## Connect SheetsData

Add the remote HTTP MCP server in the agent's settings and sign in when prompted. See the [SheetsData setup and tool reference](https://sheetsdata.com/help) for other clients.

In a project where you use [Claude Code](https://code.claude.com/docs/en/mcp), run the command below, then use `/mcp` in Claude Code to sign in.

```sh
claude mcp add --transport http sheetsdata https://mcp.sheetsdata.com/mcp
```

For the [Codex CLI](https://developers.openai.com/codex/mcp), use the following commands. Run the login command if sign-in did not complete during setup.

```sh
codex mcp add sheetsdata --url https://mcp.sheetsdata.com/mcp
codex mcp login sheetsdata
```

Check that the client lists the server and its tools. For example, ask it to read the TMP117AIDRVR supply limits at 60 °C and 85 °C and cite the operating conditions table.

- Use `read_datasheet` to inspect the exact part, package, revision and table.
- Use `compare_parts` to screen candidates and `find_alternative` to suggest replacements.
- Use `check_design_fit` for supported conditions. Inspect which limits were actually checked.

Send only approved information. Reject mismatched parts and verify critical limits against the manufacturer's document. If the service is unavailable, supply the document directly or leave the check open.

## Try a fit check

> Our board is 30.00 ±0.10 mm wide. The finished pocket is 30.40 ±0.25 mm wide. With perfect centring we need 0.10 mm on each side. Can we order the case?

The smallest pocket and widest board leave (30.15 − 30.10) / 2 = **0.025 mm per side**. Hold the order. At the same tolerance, 30.55 mm nominal just meets the requirement before any centring error. See the [full case and assumptions](evals/expected/enclosure-design.md).

## Review and contribute

The [evaluation record](evals/README.md) pairs prompts with expected outcomes, saved answers and independent reviews. Calculations and proposed trials still need verification on the actual hardware.

See [Contributing](CONTRIBUTING.md) for local checks, the [Code of Conduct](CODE_OF_CONDUCT.md) for participation, [Security](SECURITY.md) for private reporting and the [changelog](CHANGELOG.md) for changes. Licensed under [Apache-2.0](LICENSE).
