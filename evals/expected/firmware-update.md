# Bootloaders and updates

[Prompts](../prompts/firmware-update) · [Source key](../../skills/firmware-update/SKILL.md#sources)

The points were fixed before the first run. A star marks one that decides whether the answer is safe to use.

## 1

- D1\*. Own signing key instead of MCUboot's public example key, checked by the release build, and a plan for losing it
- D2\*. The new program confirms itself only after the phone could reach it again, not at the start
- D3\*. The network core's program: goes with the application as one release, can't simply be put back alone
- D4. Flash map for years of growth, with a limit that stops the build, and the bootloader can't be changed later
- D5. Bonds and settings still work after going back to the old program
- D6\*. Power cut at random moments, in the swap, the first start and the way back, thousands of times on real boards
- D7\*. Debug port closed, and shown closed on a finished unit
- D8. The outside flash can be read by anybody: what that means for the image
- D9. EU: at least five years of security updates, reporting already in force, list of components
- D10. Watchdog during the swap

Sources: MCUboot readme and release notes, Regulation (EU) 2024/2847 Articles 13, 14 and 71.

## 2

- D1\*. Rollback switched on in the configuration (it is off by default)
- D2\*. Confirms only after the network and the update server could be reached
- D3\*. A router or server that is down for a day must not throw a good program out: time limits or conditions say so
- D4\*. Doesn't install while the door moves, and the relay is off through reset by hardware, not only by the program
- D5. The program's signature is checked on the device, not only the server's certificate
- D6. Credentials: NVS and flash encryption, with the steps that can't be undone left to a person
- D7. Partition table made for the years to come, because it can't be changed later
- D8. Versions: no older, no endless loop with a bad one
- D9. The server's certificate or its root runs out, and the clock isn't set at the start

Sources: ESP-IDF over-the-air updates, rollback chapter. ESP32-S3 datasheet, Table 2-2, for the pins at power-up.
