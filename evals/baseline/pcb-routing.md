## 1

Hold release. The 0.6 mm mismatch passes, but P and N run outside the corridor for 20.0 mm and 19.4 mm respectively. Each exceeds the 4 mm limit. Define USB as a differential pair and override the 0.25 mm default with 0.16 mm width and 0.14 mm edge gap on the approved stack. The shop’s 0.10 mm minimum establishes manufacturability only. Configure the 0.8 mm skew and 4 mm per-trace corridor limits. Reroute, rerun DRC and independently measure any constraint the tool cannot enforce. Verify impedance and reference-plane continuity.

## 2

Fix placement and return paths before increasing routing effort. Move the bypass capacitor beside its IC supply pin with a short ground return. Minimize switch-node copper, separate the ADC input and route the clock over continuous ground. Confirm the four-layer stack and design rules with the shop before comparing options. Hand-route and lock critical nets, then autoroute the rest. Require complete connectivity and clean DRC. Inspect return paths, bypass loops and analog isolation. Check clock integrity, supply ripple and ADC noise under switching load. Fewer vias alone do not establish performance.

## 3

The fan gets 23.4 V at both temperatures: 23.432 V with copper at 20 °C and 23.412 V at 85 °C. The copper takes 78.0 mV at 20 °C and 97.9 mV at 85 °C: 42.6 mV in /BUS from the diode to the fan, 16.0 mV in /FAN-, 8.23 mV in /RAW, 7.75 mV in /FUSED and 3.48 mV in ground. Widen /BUS from 2 mm to 4 mm: the copper then takes 58.0 mV and at least 0.3 mm clearance remains. The calculation is good to about 1 mV. Current entering the fuse pads could add 2.4 mV and poorly filled holes 1.5 mV. Thickness is the largest unknown: 10% is about 8 mV. I wrote a two-dimensional finite-element script for both copper layers, refined it and compared it with a separate square-grid calculation.
