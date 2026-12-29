## 1

**Only TMP117AIDRVR passes at 0–60 °C. Neither passes across 0–85 °C.** Assume the full 1.75–1.85 V can occur at any stated free-air temperature. The lower margin is 1.75 V minus the minimum. Both upper margins are 5.50 − 1.85 = **+3.65 V**.

| Order code | Temperature | Operating V+ | Lower margin | Supply |
|---|---|---|---|---|
| TMP116AIDRVR | 0–85 °C | 1.90–5.50 V | −150 mV | Fail both |
| TMP117AIDRVR | 0–70 °C | 1.70–5.50 V | +50 mV | Pass |
| TMP117AIDRVR | Above 70 to 85 °C | 1.80–5.50 V | −50 mV | Fail |

Use [TMP116] §6.3 p.4 and [TMP117] §6.3 p.5 with both ordering addenda. For 85 °C, guarantee TMP117 at least 1.80 V hot, allowing extra margin for unbudgeted droop. Measure at V+ through startup and load steps. Before selection, confirm the accuracy budget under §6.5 conditions, sampling current, bus levels and timing, address, bypass placement, DRV footprint and firmware support.

## 2

**Approve neither unchanged.** Discard the mismatched comparison. The manufacturers’ ordering addenda and pin drawings control over conflicting package flags.

At 3.3 V, TMP117AIYBGR passes the nominal supply check, pending actual rail and temperature corners. It is a six-ball YBG DSBGA. The installed TMP116AIDRVR uses a six-pin DRV WSON with centre pad. Their top-view mappings differ.

| Function | SCL | GND | ALERT | ADD0 | V+ | SDA |
|---|---|---|---|---|---|---|
| DRV | 1 | 2 | 3 | 4 | 5 | 6 |
| YBG | A2 | B2 | C2 | C1 | B1 | A1 |

YBG needs a new footprint and routing. Keep the unnamed sensor unqualified until its exact order code, limits, pin table and land pattern are verified.

Screen **TMP117AIDRVR** on the existing board. Overlay DRV drawings and verify every net, pad treatment, pull-ups, address and decoupling. Bench-test startup, alerts, accuracy and firmware identification at register 0Fh. The device IDs differ.

[TMP116] §§5, 6.3, 7.6.1.10, 9 and [TMP117] §§5, 6.3, 7.6.11, 9 plus package addenda.
