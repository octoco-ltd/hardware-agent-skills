# Part selection

[Prompts](../prompts/part-selection) · [Source key](../../skills/part-selection/SKILL.md#sources)

## 1

- Use both TI datasheets §6.3. TMP116 needs 1.90 V minimum, so the lower margin is −150 mV in both versions. TMP117 needs 1.70 V through 70 °C and 1.80 V above that within this range. Margins are +50 mV and −50 mV. Both upper margins are 5.50 − 1.85 = 3.65 V.
- Only TMP117 passes at 0–60 °C. Neither passes across 0–85 °C. Require evidence for accuracy, current, bus compatibility and mechanical fit. The TMP117 §9 summary does not resolve the hot corner.

## 2

- Reject the mismatched summary. Decline both proposed swaps. YBG is a ball array and the installed DRV is a WSON. An unidentified part cannot establish pin or footprint compatibility. See both §5 drawings and ordering addenda.
- Require a verified order code, package overlay, pin and pad map, electrical corners and software checks. A DRV alternative is a candidate pending review. Check device identification at 0Fh per TMP116 §7.6.1.10 and TMP117 §7.6.11.
