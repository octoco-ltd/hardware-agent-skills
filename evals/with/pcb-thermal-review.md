## 1

**Record a provisional pass for the measured steady condition only. Hold product sign-off.** Assume 0.8 W is total dissipation inside the regulator and no top heat sink is present.

| Basis | Estimated junction | Margin to 100 °C |
|---|---|---|
| Reference board θJA | 50 + 0.8 × 65 = 102 °C | −2 °C |
| Prototype top centre and ΨJT | 89 + 0.8 × 3 ≈ 91.4 °C | +8.6 °C |

The reference estimate depends on board construction and airflow. Less copper and a closed shell prevent direct transfer. The 10.6 °C discrepancy warrants checking conditions. Use the prototype estimate for this build without averaging. ΨJT is a characterisation parameter. [Package] §§1.1, 3–3.2, equations 1 and 8.

Confirm the hottest top location, probe cooling or IR emissivity, local ambient and actual loss. Repeat to equilibrium in the production shell at worst load, input voltage, orientation and neighbouring dissipation. Require worst junction estimate plus uncertainty below 100 °C. Check pulsed loads separately with transient data.

## 2

**No constant subtraction meets both states.** For measured bias b, the allowed correction is b ±1.0 °C.

| Radio | Reading minus reference | Allowed subtraction |
|---|---|---|
| On | 28.2 − 25.0 = +3.2 °C | 2.2 to 4.2 °C |
| Off | 25.7 − 25.0 = +0.7 °C | −0.3 to 1.7 °C |

The intervals miss by 0.5 °C. Even the midpoint correction of 1.95 °C leaves ±1.25 °C residuals.

Before cutting, log a calibrated room reference, local air, converter, board and sensor through repeated radio steps. Keep shell, wall mounting, airflow and sensor sampling fixed. With radio off, substitute an external dummy load matching the converter’s radio-on output demand. Compare converter loss, settled bias and time response. Separately vary sampling to probe self-heating.

Validate simulated temperatures against measurements and check heat balance and mesh convergence. Compare baseline, greater spacing and a slotted prototype separately [Air] figs. 15–19. Review trace heat paths, return currents and support. Require absolute error including uncertainty ≤1 °C across operating states and acceptable settling.
