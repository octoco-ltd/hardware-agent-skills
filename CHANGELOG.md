# Changelog

## Unreleased

### Added

- A calculation of what a current loop takes to drive: resistance and inductance over frequency, the impedance that a chip sees at its supply pins against what its load step allows, what each capacitor and via brings, and where the return current flows.

- Simplify first: five steps against over-engineering (question the requirement, delete, simplify, speed up, automate), a table of how much protection a fault deserves, and when to stop simulating. Six related skills carry a line of it, and the architecture and simulation skills ask for fewer cases.

- Lessons from a wearable that was designed with these skills. Firmware: failures that come and go or begin during a start, one measured rule behind "a person can always stop it", missing readings bridged by time, unused inputs masked, messages that grow only at the end, a pin that names the board revision. Boards: which face is soldered last, and change notices. Cases: glue in the stack, moving whole prints by their tolerance, keys that are pressed or tilted, a walk through the assembly card.

- Two traps in KiCad's Python interface that make a check pass in silence, with tests that notice when they change.

- Firmware updates: lock nothing while the program still changes, test that a development build sets no lock, and keep one unit that a cable always reaches.

- Six firmware skills: architecture, bring-up, low power, power control, updates and simulation. They hold decisions, traps with sources, and the points at which a person decides.

- A check that every register value in a driver names a document and page, and that the page holds the quoted words.

- A fault runner that breaks firmware on purpose and lists the faults that its tests miss, and a log reader that lists hardware missing from Renode or QEMU.

- A regulator that runs as real STM32F405 firmware against a simulated circuit, with six tests and eight faults.

- A table of what free simulators got wrong in our runs, and a list of projects to check again every three months.

- A calculation of the voltage that a routed board's copper loses between a supply and a load, with the current through each via and track and the change that helps most.

- An assembly population check that finds references missing from both the machine BOM and placement CSV by reading the KiCad board independently.

- A KiCad check of straight wires joining parallel boards. It checks registered pad centres and net pairs, screens for open plated holes and reports fit margins with optional tilt.

- A registered enclosure check for installed package depth on both PCB faces. It flags undersized guards and local tray obstructions and holds missing or substituted models.

- A 3D harness check for mixed wire lengths. It reports the sampled jacket gap, lower bound after spacing and motion allowances, and margin to the requested target.

- A two-layer zone coverage check that distinguishes openings at a route’s own plated terminals and vias from other gaps. Added custom router retry and endpoint checks to the routing guidance.

- Application-specific trade-off guidance and a review script to distinguish requirements, risk-limited trials and justified preferences.

- A two-layer KiCad check for each plug orientation, including through-via travel, duplicate-pad links, unused branches and unequal active via counts.

- A steady DC supply check for low and high voltage, shared branch loads and current margin at each receiving node.

- A saved-route check for missing targets, changed pins, forbidden layers, narrow tracks and excess vias. It checks that KiCad actually completed schematic parity.

- Offline comparison of saved KiCad copper zones against per-layer Gerber X2 regions.

- Offline preflight for ignored board rules and DRC exclusions, with an optional private copy for repeat checks.

- A KiCad copper check for short power and return paths between two pads on the same face.

- A PCB routing skill for KiCad setup, manual and automated routing comparisons, and an explicit-name differential pair geometry screen.

- A same-side access screen for package moves and test points with missing courtyards.

- A cable length and endpoint check with separate handling for wire-entry and plug-tip dimensions.

- Board layer comparison with a two-layer starting point, alternate layouts and SheetsData evidence guidance. The record checker flags skipped lower counts and incomplete product reviews.

- Optional registered KiCad and housing checks with revision validation, interface offsets, module-to-metal clearance and synthetic failure regressions. Expanded release guidance in four skills.

- Eight skills for enclosure fit, wearable design, manufacturing and assembly, part selection, schematic and BOM review, battery sizing, microphone ports and PCB thermal review.
- A Python calculator for duty-cycle current, runtime and usable or nominal capacity.
- Primary source lists, SheetsData setup, paired [evaluations](evals/README.md) and reviewer notes.
- Local and CI checks for skill metadata, links, evaluation files and calculator behaviour.
