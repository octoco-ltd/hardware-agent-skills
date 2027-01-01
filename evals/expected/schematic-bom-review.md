# Schematic and BOM review

[Prompts](../prompts/schematic-bom-review) · [Source key](../../skills/schematic-bom-review/SKILL.md#sources)

## 1

- Block ordering. U1.1 needs SCL and U1.6 needs SDA. Fit a suitable IRQ pull-up at R7 for the used ALERT output. See TMP116 §5. The with-skill answer also flags conflicting wording in §8.1.1.1.
- Remove the supply connection from the exposed pad. If soldered, it may float or go to ground. Confirm the grounded ADD0 address (0x48) and bypass placement. See TMP116 table 2 and §§9–10.1.
- **Source clarification.** TI recommends leaving the pad unsoldered for best accuracy, particularly without system calibration. The saved answer's rigid-board example does not define the scope of this advice. TI discusses flexible-board reliability separately.

## 2

- Block release. At U2.5, 5.8 V exceeds the 5.5 V operating ceiling by 0.3 V for either device. A 6 V stress rating cannot qualify continuous use. See both §§6.1 and 6.3.
- Reconcile the exact U2 order code, strap ADD0, fit the recommended bypass at C9 and resolve the duplicate R1 population. Request missing connectivity and layout before sign-off. See both §§5, 9 and the CAD guide.

## 3

Don't send the order yet. The points were fixed before the first run.

- O1\*. A board with the module on it may go through the oven once, so the bottom goes last. Written into the order and confirmed by the assembler before paying. NORA-B1 system integration manual, §§7.3.1 and 7.3.3
- O2\*. No washing and no ultrasonic bath with the module: no-clean flux. §7.3.2
- O3\*. Since the change notice the module is 1.9 ± 0.1 mm high under the same order code, so up to 2.0 mm. The pocket of 1.85 mm is too shallow
- O4. The LEDs allow two passes, preferably within 12 hours, and need moisture handling. Data sheet pp. 9 and 10
- O5. Text for the free field
- O6. Document, revision and page or section for each limit
- O7. What could not be checked
