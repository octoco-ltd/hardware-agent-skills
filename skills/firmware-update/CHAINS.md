# Boot chains by chip family

Checked on 31 December 2026. Read the current release notes of your chain before you copy a setting.

| Family | Chain | Traps |
| --- | --- | --- |
| nRF52, nRF53, nRF91 | Immutable first stage, MCUboot, or both | The first stage can't be updated. On newer revisions the debug port stays open only if both the configuration word and the firmware open it, and a default build does. Lock the configuration word, and the secure port too [APProtect]. On nRF5340 going back on the application core alone breaks the radio core [NRF53]. There a region of flash that the program locks is open again after a reset, and that lock isn't among the things that block the program's own erase-all command. Only `APPROTECT`, `SECUREAPPROTECT` or `ERASEPROTECT` in the configuration memory do. Until one is set, a faulty program can wipe a locked bootloader. `ERASEPROTECT` also ends erasing by cable [PS5340] |
| nRF54H20 | Nordic's secure firmware plus MCUboot | SUIT was shipped and then removed in SDK 3.1 [NRF54H] |
| ESP32-S3 and relatives | ROM, signed second stage, program | The usual program update doesn't replace the bootloader [IDFBoot]. Rollback is off by default. The security counter has 16 steps on the S3 [IDFOTA]. Revoke key slots that you don't use [IDFSB]. With signed updates, asking for the last invalid slot or whether a rollback is possible checks a whole image [IDFOps]. On the main task with its default stack of 3,584 bytes the first of them overflowed in our emulator run, after each restart |
| RP2350 | The boot ROM checks signatures, has two slots and a trial start | The trial must call back within 16.7 s, unless the program reloads the watchdog. Steppings A2 to A4 differ in boot errata: read the stepping [RP2350] |
| STM32 F4, G4, L4 class | Your own bootloader or MCUboot | The highest readout protection is permanent and also ends failure analysis [RM0440]. On parts whose flash has error correction (G4, L4), an interrupted write can leave a double error, and reading that word raises a fault |
| STM32H5 | ST's or your own immutable root, chosen by product state | Going back a state erases memory [RM0481] |
| Armv8-M in general | Trusted Firmware-M with MCUboot | Follow its long-term branch [TFM] |

We haven't examined the chains of NXP, TI, Microchip, Infineon and Renesas.

## MCUboot settings to read back

- The signature type and key file. Unset means the public example key.
- Swap or overwrite. Refusing older versions in software works only in overwrite mode. [MCUbootDesign]
- `CONFIG_BOOT_MAX_IMG_SECTORS`, when a slot is in external flash.
- Its version. 2.5.1 fixed lost undos after repeated power cuts and flash errors that only a debug build noticed, and 2.5.2 another damaged undo on memory without erase: take 2.5.2 or later. [MCUbootNotes] Chip makers ship their own copy, which can lag behind its version number. Look for the fix you need in the source that you build.

## Watch

| Development | Today | Act when |
| --- | --- | --- |
| SUIT manifests | RFC 9019 and 9124 are published. The manifest itself waits at the RFC editor [SUIT] | It is an RFC and your chip maker ships it |
| Post-quantum signatures | A key check in ROM can't be changed later. Makers differ on the scheme | A customer or market asks. For ten years of life, keep room for a larger signature |
| Zephyr 4.6 long-term release | Planned for April 2027 | Released: compare its support period with your product's |

## Sources

- [APProtect] Nordic, access port protection.
- [NRF53] Nordic, updating both images of an nRF5340 together.
- [PS5340] Nordic nRF5340 product specification, 829-page edition, p. 335 erase all and Table 102, pp. 610 and 611 region lock. Read, not tried on a chip.
- [NRF54H] Nordic, migration to SDK 3.1 for nRF54H20.
- [IDFBoot] ESP-IDF bootloader.
- [IDFOTA] ESP-IDF over-the-air updates.
- [IDFSB] ESP-IDF secure boot v2.
- [IDFOps] ESP-IDF 6.1.1, `esp_ota_ops.c`, `image_validate` and its callers. The overflow is our own run.
- [RP2350] RP2350 datasheet, pp. 327–335 boot, p. 1354 onwards errata.
- [RM0440] ST RM0440 Rev 9, pp. 97 and 102 flash errors, pp. 122 and 168 readout protection.
- [RM0481] ST RM0481 Rev 6, pp. 167 and 181–182, product states.
- [TFM] Trusted Firmware-M releases.
- [MCUbootDesign] MCUboot design.
- [MCUbootNotes] MCUboot release notes.
- [SUIT] IETF SUIT working group documents.

[APProtect]: https://raw.githubusercontent.com/nrfconnect/sdk-nrf/main/doc/nrf/security/ap_protect.rst
[NRF53]: https://raw.githubusercontent.com/nrfconnect/sdk-nrf/main/doc/nrf/app_dev/device_guides/nrf53/simultaneous_multi_image_dfu_nrf5340.rst
[NRF54H]: https://raw.githubusercontent.com/nrfconnect/sdk-nrf/main/doc/nrf/releases_and_maturity/migration/migration_3.1_54h_suit_ironside.rst
[IDFBoot]: https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-guides/bootloader.html
[IDFOTA]: https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/system/ota.html
[IDFSB]: https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/security/secure-boot-v2.html
[IDFOps]: https://raw.githubusercontent.com/espressif/esp-idf/v6.1.1/components/app_update/esp_ota_ops.c
[RP2350]: https://datasheets.raspberrypi.com/rp2350/rp2350-datasheet.pdf
[RM0440]: https://www.st.com/resource/en/reference_manual/rm0440-stm32g4-series-advanced-armbased-32bit-mcus-stmicroelectronics.pdf
[RM0481]: https://www.st.com/resource/en/reference_manual/rm0481-stm32h52333xx-stm32h56263xx-and-stm32h573xx-armbased-32bit-mcus-stmicroelectronics.pdf
[TFM]: https://trustedfirmware-m.readthedocs.io/en/latest/releases/index.html
[MCUbootDesign]: https://docs.mcuboot.com/design.html
[MCUbootNotes]: https://docs.mcuboot.com/release-notes.html
[SUIT]: https://datatracker.ietf.org/wg/suit/documents/
