## 1

The reference calculation gives 50 + 0.8 × 65 = **102 °C**, 2 °C over the limit. The smaller copper area and closed shell make that θJA unreliable for predicting this board’s temperature. Using the measured package top and applicable ΨJT gives 89 + 0.8 × 3 = **91.4 °C**, an estimated 8.6 °C margin. [TI SPRA953D, §§1 and 3](https://www.ti.com/lit/an/spra953d/spra953d.pdf)

Record a provisional pass for this prototype at the tested condition. Before release, verify dissipation and probe accuracy, then repeat in closed production units at worst ambient, load and neighbouring heat. Require the upper estimate including measurement and model uncertainty to stay below 100 °C.

## 2

**No constant works.** Errors are +3.2 °C on and +0.7 °C off. Even subtracting the midpoint, 1.95 °C, leaves ±1.25 °C.

Hold mounting, airflow and sampling fixed. Log reference air, internal air near the sensor, PCB temperatures at both components, converter losses and sensor readings through repeated radio cycles to equilibrium. With radio off, reproduce its converter load using an external dummy load. Repeat with the cover removed. If the dummy load reproduces the bias while local air stays cool, investigate board conduction. If local air tracks the bias and opening helps, investigate ventilation. Compare any slot prototype against an intact control across ambient and duty cycles. [TI SNOA966B, §§2–4](https://www.ti.com/lit/an/snoa966b/snoa966b.pdf)
