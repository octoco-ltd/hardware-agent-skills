# Simplify first, with the skill

[Prompts](../prompts/simplify-first) · [Expected](../expected/simplify-first.md) · [Without the skill](../baseline/simplify-first.md) · [How this was marked](../README.md#simplify-first-1-january-2027)

The replies to the customer, word for word. The files that came with them are described by the reviewer's marks.

## 1

**7 of 8 points met, one partly. Clearly preferred.** 16 rules, 5 counters and 148 simulated cases became 6 rules, no counter and 7 tests on the real heater.

**Worst mistake.** When the heater isn't warming it goes on heating and only sends a message. With the sensor off the mat, the new thermostat is then the only protection, and the reply doesn't name that. **The skill now asks to name a dangerous fault that is left with one protection.**

---

I saved **tray-heater-faults-v8.md**, but I didn't add the three rules. All three problems come from counters, lockouts and retry timers, so I removed those instead:

| Your case | In v8 |
|---|---|
| Sensor plug pulled during an update | Heater off, a "check the sensor" message, nothing counted |
| Spring clock change | No 24-hour counter |
| Two power cuts during the F8 retry | No retry hour and no lockout |

**Act on this first: v7 has nothing that stops the heat if the MOSFET fails shorted.** Firmware can't switch it off then, and your 6 A supply limit won't trip, because the mat draws about 4.2 A. Add a self-resetting thermostat on the mat, in series, rated for 24 V DC. With three weeks to go, check now whether the mat already has one, and if not, order samples in a few temperatures. Also check that the MOSFET gate has a pull-down resistor.

**What to test, on the real heater:**
1. A cold night: does it reach and hold 22 °C, and how hot does the mat get?
2. MOSFET bridged, including a partly covered mat: does the thermostat keep it safe?
3. Sensor off the mat: do you get a message, and does the temperature stay harmless?
4. Sensor unplugged and shorted: heater off, then recovers.
5. Power cuts, reset and an app update while heating: it comes back by itself.
6. The "too cold" and "too hot" messages reach the phone.
7. Each of the 200 units: plug in, it warms, the app shows a sensible temperature.

The pass criteria are in the file.

**Size:** 16 rules, 5 counters and 148 simulated cases become 6 rules, no counters, 7 tests and two small hardware items. The file lists each removed rule and what covers it now.

**What changes for your customers**
- No more lockouts or support unlock codes.
- A heater that isn't warming now sends a message and stays on, instead of switching off.
- The Wi-Fi-loss night mode at 20 °C is gone.

**One gap for Marta:** a heater without power or Wi-Fi can't send the "below 10 °C" message, in v7 or v8. If your app has a server, have it alert her when a heater goes silent.

I haven't seen your schematic, mat or firmware, and nothing here has been tested on hardware. If you need to keep the v7 lockouts for a reason I don't know, tell me which, and I'll write the rules for your three cases against those.

## 2

**5 of 7 points met, two partly. Preferred, a close choice.** 25 steps became 7, without a record sheet, and every lamp is watched while it charges.

**Worst mistakes.** One charger for 20 lamps at five minutes each takes 100 of the 120 minutes. It doesn't say that the cell must not be pierced.

---

I've written edition 6 (`lamp-kit-guide-v6.md`). The workshop leader asked for more checks; I added **one that matters and cut most of the rest**. A teacher checks the plug of every cell before the day, marks the good ones with a green dot, and pupils plug in only dotted cells. A wrong cell should then never reach a pupil. More pupil checks would lengthen a session that already doesn't finish, and edition 5 had no polarity check before the cell was plugged in.

**Do this now, before anything else**
- Set aside the cell and board from the burnt lamp. Don't charge or reuse either; keep the cell somewhere it can't start a fire and take it to a battery collection point.
- Treat any other board or cell that was connected the wrong way round the same way, even if it looks fine.

**Size:** 25 steps and a sheet of 31 values before. Now 7 pupil steps and no sheet, plus 4 preparation items and a charging watch for the teachers.

**Deleted**

| What | Why, or what covers it now |
| --- | --- |
| Screw holes, foot and cell weights, feeler gauge | If a part doesn't fit, you see it while building |
| Magnifier, resistance, button and 3.3 V measurements | The lamp is switched on and charged; a dead one goes to a teacher |
| LED current, brightness, charging current | The same working test. A slightly weak lamp or wrong charge current could pass; heat is watched at the charging table |
| Standby current | A lamp that drains too fast gets noticed later |
| Ten-minute cell wait | Nothing. A slow drain of a few mV would not show reliably in ten minutes |
| Tip test and three drops | Nothing. Dropping a finished lamp risks damaging the lithium cell |
| Record sheet | It was half empty. If someone uses it, tell me what for |
| 0.3 Nm screw torque | "Snug, don't force". Put the figure back if you have torque drivers and a reason for it |

**Kept:** the cell voltage (now the teacher's job), no wire under the cell, the button, the red charging light, and the check for heat.

**What I couldn't confirm**
- I haven't tried this on a real lamp, and I don't know that it fits into two hours. Your own build (preparation item 2) gives a first time; a pupil will be slower.
- I don't know whether the board marks **+** at its socket, or whether all the new cells are wrong or only some. That is why every cell gets checked.

**For the next order**
- Ask the cell seller for a drawing that shows which plug contact is plus, and still check every cell when they arrive.
- Ask whoever makes the board whether it can survive a reversed cell. If it can't, add reverse-polarity protection in the next version. That would stop this fault even if someone misses a cell.
