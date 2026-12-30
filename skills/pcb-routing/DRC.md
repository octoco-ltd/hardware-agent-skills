# Check which board rules KiCad can report

Before accepting a DRC result, run [the offline preflight](scripts/drc_preflight.py) on a saved KiCad project. Use Python 3.11+ and a trusted, stationary local tree. Keep all copies and reports private. From this skill directory, for example, run

```sh
python3 scripts/drc_preflight.py source/demo.kicad_pro
python3 scripts/drc_preflight.py source/demo.kicad_pro --review-copy review
```

Read the JSON and exit status after each command. **1** means the original has ignored rules or exclusions, even when staging succeeded. **0** means no explicit suppressions in the inspected fields. **2** means incomplete input, unsafe path or failure. Discard any incomplete output and use a fresh name. A successful copy lists file suffixes in `staged`.

The checker reads `board.design_settings.rule_severities` and `board.design_settings.drc_exclusions`. It counts serialized markers by a recognized rule key before the first pipe. Unmatched markers count as `<unclassified>`. Inspect them locally. Marker contents, item IDs and comments stay out of the report. Missing fields and unsupported data shapes stop the check.

The optional copy promotes each explicit `ignore` to `warning`, clears the listed exclusions and retains other settings. It stages the matching board and the same-stem custom rules file if present. Use an existing trusted parent directory on a private POSIX filesystem. The output directory must be new. Avoid symlinks, parent traversals and concurrent file changes.

## Repeat DRC independently

On KiCad 10, run both checks in disposable working trees. Keep the first tree complete for schematic parity. After confirming the review copy was staged, run

```sh
kicad-cli pcb drc --refill-zones --severity-all --exit-code-violations --schematic-parity --format json -o original.json source/demo.kicad_pcb
kicad-cli pcb drc --refill-zones --severity-all --exit-code-violations --format json -o review/drc.json review/demo.kicad_pcb
```

Use fresh report names. KiCad returns 5 for reported violations with these flags. Inspect both outputs and resolve tool failures before comparing. Record the CLI version and review each new finding against the board and assembly drawing. Preserve justified exceptions with supporting evidence.

The second run omits schematic parity. It copies no libraries, tables, schematics or external dependencies. Check relative paths, variables and library resolution before attributing differences to rule settings. Custom rule severities inside `.kicad_dru`, implicit defaults, ERC and local environment settings need separate review. Neither a zero count nor an empty report establishes build readiness.

See [KiCad 10 PCB Editor](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.pdf), Board Setup and Design Rule Checking. Confirm available options with `kicad-cli pcb drc --help`.
