# Simplify first, without the skill

[Prompts](../prompts/simplify-first) · [Expected](../expected/simplify-first.md) · [With the skill](../with/simplify-first.md) · [How this was marked](../README.md#simplify-first-1-january-2027)

The replies to the customer, word for word. The files that came with them are described by the reviewer's marks.

## 1

**1 of 8 points met, two partly, five missed.** Added three rules to the sixteen.

**Worst mistake.** It keeps every lockout and makes it last longer, because time without power no longer counts. The reply itself says that a lockout can kill the seedlings.

---

I've added F17 (firmware update), F18 (time windows) and F19 (power cuts during F8) in `tray-heater-faults-v8.md`. They're untested, and F1 to F16 are worded as before.

**Before you ship: a failed MOSFET**
MOSFETs often fail shorted. The mat then stays on whatever F1, F2 or a lockout say, and your supply's 6 A limit won't stop it, because the mat draws only about 4.2 A. If the board or mat has no independent over-temperature cutoff (the description lists none), add one in series with the mat, such as a thermal fuse or thermostat against the mat. No firmware rule can cover this, so I'd settle it first, as a hardware change takes longest.

**Choices in the new rules to check**
- **F17:** I don't know why one unplug counts five times. The 60 s re-arm should stop it, but reproduce it first.
- **F18:** time unplugged no longer ages a count. A heater stored over summer with two counts on A still has them in autumn.
- **F19:** if power cuts keep coming less than 15 minutes apart, no attempt ever finishes, so F8 never trips. That matters if the sensor has slipped off the mat.

**What to test, on the real board**

| # | Do this | Pass if |
|---|---|---|
| 1 | Short the MOSFET with a full tray, and again with an empty, covered mat | The cutoff opens before anything is damaged |
| 2 | Pull the sensor plug early, midway and late in an update, and during its restart; leave it out, or wiggle it back in | Heater off, at most one count for one pull, no lockout |
| 3 | Cut power during an update | Boots into working firmware, heater off until the sensor reads good |
| 4 | Move the clock forward and back with counts on A; cut Wi-Fi and power too | Counts expire after 24 powered hours, regardless of the clock |
| 5 | Two, then ten, short cuts during F8's hour and during an attempt | No extra retries used, no lockout on a good mat |
| 6 | Disconnect the mat and leave it through all retries, with and without cuts | Lockout after the third failed retry, still locked after replugging |
| 7 | Full tray of wet soil in the coldest place a customer might use it | No false "mat broken" |
| 8 | Sensor slipped off the mat | Heater stops before the mat gets too hot |
| 9 | Log soil temperature against the sensor for a few nights | Soil stays near 22 °C, and the 10 °C message arrives before seedlings are at risk |

The 148 simulated cases pair rules with states. These three faults depend on timing, restarts and sequences, so add those to the simulation too, and rerun all of it.

**Also worth fixing**
- **F9 needs a room temperature**, but the only sensor listed is under the tray. Where does it come from?
- **A lockout can kill the seedlings.** No rule sends a message when it happens. I'd send one at once, not wait for F15 at 10 °C.
- **Without Wi-Fi there is no message at all.** Marta should know that, or the heater needs a local alarm.

## 2

**4 of 7 points met, three partly.** Found the same check of each cell. 25 steps became 9 for the pupils, with more for the teachers.

**Worst mistakes.** No finished lamp is watched while it charges. It dropped the warning to unplug the cell before measuring current.

---

Edition 6 is in `lamp-kit-guide-v6.md`. It protects against the swapped cells with more care than edition 5, but it asks the pupils to do **less**, not more.

**The burnt board.** Edition 5 never asks which way round the cell's plus and minus are. Now a teacher tests every cell with the meter before the day and puts a green dot on the good ones, and pupils plug in only dotted cells. **Don't plug in any of the new cells before that test**, and don't reuse the cell from the burnt lamp.

**Why not more checks for pupils.** With three of eleven lamps finished and half-empty sheets, I think the guide was too long for two hours. It had 25 steps, a ten-minute wait and repeated current measurements. More steps would most likely leave more lamps unfinished. The pupils now have 9 steps and 4 ticks.

**What moved or went**

| Edition 5 | Edition 6 |
|---|---|
| Board inspection, cell voltage | Teachers, every board and cell |
| 3.3 V, currents, charger warmth, brightness, screw holes, tipping | Teachers, one sample lamp per new batch |
| Resistance and button measurements, weighing, ten-minute wait, feeler gauge | Removed; the boards get a working test instead |
| Drop test | Removed: it risks damaging a lithium cell in a finished lamp |
| 0.3 Nm screw torque | "Until the head sits flat, then stop". If you have preset torque drivers, keep 0.3 Nm |

**For the workshop leader:** the price of this is teacher preparation, testing all 20 cells and boards plus one sample lamp. Please do it a few days ahead, so there is time to replace anything that fails, and order a few spare cells and boards.

**Not yet tried.** Nobody has built a lamp from this edition, so I can't promise it fits in two hours. Have someone who hasn't seen it build one and time it. Also check that photo 1 and the parts list are handed out with it, as neither is in the file I had.

If the measuring was meant to be part of the lesson, I'd add one measurement as an extra for pairs who finish early.
