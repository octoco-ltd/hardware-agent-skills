# Seed tray heater, fault handling, version 7

ESP32-C3 on our own board. A MOSFET switches a 24 V, 100 W heating mat under the seed trays. One 10k NTC lies between mat and tray. Wi-Fi for the phone app. 24 V supply with its own 6 A limit. Grown out of six reviews.

Wanted by Marta, who runs the nursery: trays at 22 °C, and a message on her phone when a tray falls below 10 °C at night, because that kills the seedlings.

| Rule | When | What |
|---|---|---|
| F1 | NTC above 40 °C for 5 s | Heater off, fault counter A + 1 |
| F2 | NTC above 45 °C once | Heater off, counter A + 2 |
| F3 | Counter A reaches 3 within 24 h | Lockout. Heater stays off until the customer enters an unlock code from support |
| F4 | NTC open or shorted for 2 s | Heater off, counter B + 1 |
| F5 | Counter B reaches 5 within 1 h | Lockout as F3 |
| F6 | NTC open for less than 2 s | Use the last good value, counter C + 1 |
| F7 | Counter C reaches 20 in 10 min | Treat as F4 |
| F8 | Temperature doesn't rise 1 °C in 15 min at full power | "Mat broken", heater off, retry after 1 h, three retries, then lockout |
| F9 | F8 while the room is below 5 °C | Allow 30 min instead of 15 |
| F10 | Wi-Fi lost for 1 h | Night mode: target 20 °C, so that nothing overheats unseen |
| F11 | Wi-Fi back | Leave night mode after 10 min without a new loss |
| F12 | Restart by watchdog | Counter D + 1. Third in a day: lockout |
| F13 | Supply below 21 V | Heater off for 60 s. Counter E + 1 |
| F14 | Counter E reaches 10 in a day | Half power until midnight |
| F15 | Tray below 10 °C | Message to the phone |
| F16 | Lockout | Counters A to E are kept in flash, so that pulling the plug doesn't clear them |

Tests: 148 simulated cases, one for each pair of rules and state. All pass.
