# Firmware update, without the skill

[Prompts](../prompts/firmware-update) · [Expected](../expected/firmware-update.md) · [How this was marked](../README.md#firmware-skills-31-december-2026)

These answers are whole projects of 2,000 to 10,300 words with code, so they aren't copied here. What follows is what the independent marker found in them, without knowing which one had the skill.

## 1

**Larger model. 9 of 10 points, one partly. Judged a little worse.**

* **Code.** A full project to build, with a bootloader that can be updated and a copy of the radio's program that survives a power cut.
* **Trap found.** The program refuses every radio image sent over Bluetooth unless one more definition is set. It gives the line and a test. The other answer missed this.
* **Partly.** Never says that anybody can read the external flash.
* **Fault.** The repair of a dead radio runs after the Bluetooth stack has started. The stack halts the program instead of returning an error, so the unit restarts for ever and never uses its good copy.
* **Missing.** The undo that gets lost after two power cuts, and the hardware half of the debug lock.

## 2

**Smaller model. 5 of 9 points, four partly. Judged a little worse.**

* **Rollback.** On, with a build that stops without it. The door stays locked during the trial.
* **Trial.** Confirms after the update server answered. Without a connection it falls back 90 s after reset, which a slow router can cause.
* **Fault.** A guard against a program that crashes after it was accepted. It checks a whole image on a small stack, so it very likely crashes itself on every start. The notes promise a rollback, and the case isn't in the list of tests.
* **Partly.** Doesn't name encryption of the stored settings. The settings have 16 KB, and there is little room for a larger bootloader later.
* **Good.** Limits redirects, so a server that sends the unit in circles can't stop later updates.
