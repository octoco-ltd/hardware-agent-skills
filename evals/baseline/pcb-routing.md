## 1

Hold release. The 0.6 mm mismatch passes, but P and N run outside the corridor for 20.0 mm and 19.4 mm respectively. Each exceeds the 4 mm limit. Define USB as a differential pair and override the 0.25 mm default with 0.16 mm width and 0.14 mm edge gap on the approved stack. The shop’s 0.10 mm minimum establishes manufacturability only. Configure the 0.8 mm skew and 4 mm per-trace corridor limits. Reroute, rerun DRC and independently measure any constraint the tool cannot enforce. Verify impedance and reference-plane continuity.

## 2

Fix placement and return paths before increasing routing effort. Move the bypass capacitor beside its IC supply pin with a short ground return. Minimize switch-node copper, separate the ADC input and route the clock over continuous ground. Confirm the four-layer stack and design rules with the shop before comparing options. Hand-route and lock critical nets, then autoroute the rest. Require complete connectivity and clean DRC. Inspect return paths, bypass loops and analog isolation. Check clock integrity, supply ripple and ADC noise under switching load. Fewer vias alone do not establish performance.
