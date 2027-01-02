# Calculate what the copper loses

Width tables and a single resistance per track miss what decides most supply problems: planes with a neck, vias that share a current unevenly and the way back through ground. Use the [direct-current solver](https://github.com/octoco-ltd/board-solvers) on the saved board to get the voltage at every pin, the current through each via and track, and which change helps most. It takes about a second, so run it after each edit.

Use it before release for each supply that carries more than about 1 A, feeds a load with a tight minimum voltage or passes a layer change. Also use it when a rail measures low and to choose between a wider track, more vias and thicker copper.

## Write the question

List what sits between the pins. Find each value in the [SheetsData](https://sheetsdata.com) datasheet or the original document at the actual current and temperature, and record the page. Use the highest load current and the highest resistance for the lowest voltage. Check values that you were given against the datasheet too: a diode's drop at the actual current often outweighs all copper.

```
pin              on     idle
copper celsius   60     25
J1.1   J1.2      volts  24
F1.1   F1.2      ohms   0.005
D1.2   D1.1      drop   0.45
Q1.5   Q1.1+Q1.2+Q1.3   ohms  0.012  open
J3.1   J3.2      amps   3  0.1
```

- `volts` is a supply, `ohms` a fuse, shunt, coil or closed switch (`open` when it isn't), `drop` a diode and `amps` a load. One value for all states, or one for each.
- The order of the pins counts. A supply has its plus first, a load the pin where current goes in, and a `drop` the anode, whatever its pins are called in the footprint.
- A converter is two circuits. Its input is a load: `V_out × I_out / (efficiency × V_in)` amps at the lowest input voltage. Its output is a supply. A buck stage can also be written as its switch, diode and coil in each state.
- Join pins of one part that share a current with `+`. The solver works out the shares.
- `copper celsius` is one temperature for all copper in that state. Copper has 0.393% more resistance for each degree above 20 °C. [Copper]
- `copper legs 50` says that the leg and solder in a part's hole conduct half as well as copper. Without it the solver takes 26%, about right for brass. On a board where every current passes two or three legs this can move the answer by 5%, so look up the lead material when the margin is that small.
- `copper plating 0.025` is the wall of the vias in mm. Without it the solver takes 0.018 mm.

## Run it

```sh
git clone https://github.com/octoco-ltd/board-solvers && cd board-solvers && mkdir -p build
tools/ftlc-latest.sh && tools/ftlc -O3 -o build/dc src/dc.cpp
build/dc ../board.kicad_pcb ../question.txt --why J3.1 --against J3.2 --most 10 --answer answer.json --picture copper.html
```

[FTLC](https://github.com/rysana-os/ftlc) is the compiler that the solver is made with. It builds it in about a second, so you can also change the solver when a board needs something it lacks. Where FTLC can't be installed, any C++23 compiler does the same in about a minute: `c++ -std=c++23 -O3 -pthread -o build/dc src/dc.cpp`.

It reads the zone fills in the file, so refill and save them first, on a copy of the whole project folder if the board isn't yours to change, so that its own rules apply: `kicad-cli pcb drc --refill-zones --save-board board.kicad_pcb`. Without KiCad on the machine it takes the fills as they were saved. Say so, and leave the rule check open.

- `--why` and `--against` are the two pins of the load. With several states it explains the one where the copper takes the most. Run it again with `--state idle` for another.
- `--most` is how many causes and changes to list. Without it 3.

Read `answer.json` instead of the text when a script needs the numbers. Give the person `copper.html`, which shows volts and current density on every layer in any browser.

## Read the answer

First read `means`: your question in the solver's words, which net gives the current and which takes it. Compare every line with the schematic (`--all` or `--check` shows all of them). `Odd` marks what is probably a slip, such as milliamps written as amps. Then start at `why`. The `net`, `pin`, `track`, `via` and `area` lines before it hold every voltage and current, for when you need one.

- `why` gives the voltage between the two pins and how much of the supply the copper takes. Compare that voltage with the load's **minimum operating** voltage, less ripple and the supply's tolerance.
- `lost` adds it up for each net. `takes` names the track, via, leg, pad or area that loses it, largest first, in every net on the way there and back. A track runs from pad to pad and can be several segments in the file: widen all of them. `amps 3 to 5.9` means that another track joins or leaves on its way.
- `change` gives what is left after one change, solved again for the whole circuit. It widens one track of `takes` at a time, or makes all copper of one layer twice as thick, which is a choice for the fabricator. To widen a whole net, edit a copy and solve again. Pick by fabrication cost and room on the board. A second via is only proposed where it and its copper miss other tracks, pads and holes; whether a wider track has room isn't checked. Make the change on a copy, refill the zones, run the design rule check, then solve again.
- `off by at most` is the calculation's own error. It leaves out what the line `given` says was assumed: the temperature, the plating, the legs and the metal of the parts on their pads. It also leaves out what you typed and the fabricator's copper, which is usually the largest: 30 µm where the board file says 35 µm loses about a sixth more. Take the thinnest finished copper from the shop as the thickness in the stackup. Run it once more with `pads even` and once with `copper legs 100`, which bound how soldered pads and pins conduct, and report the range rather than the last digit.
- `part` gives the current through each fuse, diode, coil and switch. Compare every one with that part's rating, and with the value field and silkscreen of every connector and fuse on the way, hidden fields too (such as `4A slow` or `FAN 1.5 A`). Report each one that carries more than that before you report the voltages.
- `share` shows how unevenly the pins of a connector or transistor carry a current. Compare the largest with the rating of one pin.
- A `note` is something that it left out or read differently. Resolve each one before you rely on the result.
- `A/mm2` locates crowding. It is no temperature: heat spreads through the board. Check temperature separately with the [thermal review](../pcb-thermal-review/SKILL.md).

It exits 1 with the reason when it can't answer, such as a current with no way back. `can't tell` means that the file holds copper of your nets that it can't use, such as a zone without a fill: repair that and run it again. `--anyway` gives the number all the same. Use it only when you know why the copper is missing, and say so beside the result. Treat each of these as an open check, never as a pass.

Keep the line `by` with the result: it names the solver's source, the board and the question. When it says `changed since it passed the exam`, somebody altered the solver: run `exam/run` in its folder before you rely on it.

## Scope

Steady direct current. Nothing about ripple, start-up, inductance or how a converter reacts. Contact resistance and cables are yours to add as `ohms`. Check the result on the first board: measure from pin to pin with four wires at a known current and compare.

## Sources

- [Copper] NBS Handbook 100, Copper Wire Tables, February 1966, which reprints IEC Publication 28 (now IEC 60028:1925): annealed copper at 20 °C has 1/58 Ω·mm²/m and a temperature coefficient of 0.00393 per °C. The solver uses both.

[Copper]: https://nvlpubs.nist.gov/nistpubs/Legacy/hb/nbshandbook100.pdf
