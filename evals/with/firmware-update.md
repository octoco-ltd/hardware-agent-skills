# Firmware update, with the skill

[Prompts](../prompts/firmware-update) · [Expected](../expected/firmware-update.md) · [How this was marked](../README.md#firmware-skills-31-december-2026)

These answers are whole projects of 2,000 to 10,300 words with code, so they aren't copied here. What follows is what the independent marker found in them, without knowing which one had the skill.

## 1

**Larger model, second draft of the skill. 10 of 10 points. Judged a little better.**

* **Undo.** Finds that the chip maker's copy of MCUboot loses the undo after two power cuts, and mends it. Asks for 3,000 cuts on the swap and 1,000 each on the undo and on a second cut.
* **Radio.** The repair runs before the Bluetooth stack starts. All four pairs of old and new are tested.
* **Lock.** Both halves of the debug lock, tried on both cores, also while starting.
* **Fault.** One of its own settings makes the unit refuse every radio image sent over Bluetooth, and it doesn't say so. Its first test in the third week would show it.
* **Left open.** The hardest code is described, not written.
* **Change made.** The skill now has a rule for a second processor with its own program, and warns that a maker's copy of MCUboot can lag behind.

## 2

**Smaller model, first draft of the skill, ended by a time limit. 7 of 9 points, two partly. Judged a little better.**

* **Tested.** Ran a good, a crashing, an unhealthy and an unsigned program in the maker's emulator and says which runs were on an earlier revision.
* **Found by testing.** After a rollback the old program overflowed its stack and restarted for ever. Mended.
* **Honest.** "No watchdog reset in the emulator, it stayed hung." Lists the watchdogs, the wrong key, power cuts and the relay as untested.
* **Flash map.** Room for a signed bootloader, keys, factory data and a crash record, and a size limit for the release build.
* **Fault.** Nothing helps when a program crashes after it was accepted. The notes don't say so.
* **Changes made.** The skill now covers a crash after confirmation and asks to test the code that runs after a fall-back. The simulation skill warns that this emulator's watchdogs didn't fire in our run.
