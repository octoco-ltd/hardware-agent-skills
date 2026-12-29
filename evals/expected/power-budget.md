# Power budget

[Prompts](../prompts/power-budget) · [Source key](../../skills/power-budget/SKILL.md#sources)

Run the commands from the repository root. The calculator checks the repeating charge model. The voltage decision needs the separate pulse calculation.

## 1

- Convert each rail load at its own efficiency and add 0.10 mA once. The battery states are 30.10 and 0.85 mA. The mean is 6.70 mA. See Efficiency, Load and Charge §5.5.
- Reject 400 mAh. The target requires 321.6 mAh usable or 402 mAh nominal. The pack offers 320 mAh usable or about 47.76 h. Verify the 30.10 mA pulse over 2 s and cold end-of-discharge voltage. See Cell.

```sh
python3 skills/power-budget/scripts/budget.py --hours 48 --mah 400 --usable 0.8 \
  --battery-v 4 --rail-state 2 3 30 0.75 0.1 --rail-state 8 3 0.5 0.5 0.1
```

## 2

- Average (59 × 0.05 + 90) / 60 ≈ 1.5492 mA. The 96 h target needs 148.72 mAh. The 180 mAh is already usable, suggesting 116.19 h by charge alone. See Charge §5.5.
- Withhold the promise. The supplied resistive model gives 2.7 − 0.090 × 6 = 2.16 V, 0.14 V below shutdown. Replay the profile on cold aged packs while monitoring input voltage, current and reset. See Cell for the model's limits.

```sh
python3 skills/power-budget/scripts/budget.py --hours 96 --usable-mah 180 \
  --state 59 0.05 --state 1 90
```
