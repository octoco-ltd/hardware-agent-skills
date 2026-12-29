# PCB thermal review

[Prompts](../prompts/pcb-thermal-review) · [Source key](../../skills/pcb-thermal-review/SKILL.md#sources)

## 1

- Compare 50 + 0.8 × 65 = 102 °C with 89 + 0.8 × 3 = 91.4 °C. Margins to the stated limit are −2 °C and +8.6 °C. See Package §§1, 3.
- Explain the board dependence of θJA and the conditions for using ΨJT. The second estimate applies to the measured build only. Hold product approval pending uncertainty, measurement quality and worst-case testing.

## 2

- Reject constant correction. Bias is +3.2 °C and +0.7 °C. Subtractions that satisfy the stated error band lie in [2.2, 4.2] and [−0.3, 1.7] °C respectively. The intervals do not overlap.
- Log local and reference temperatures and vary heat sources under controlled conditions, for example using a remote dummy load. Compare an intact control and proposed thermal isolation. Verify results against the error limit before adopting a slot. See Air figs. 15–19 and Mesh.
