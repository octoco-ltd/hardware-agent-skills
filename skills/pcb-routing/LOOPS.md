# Calculate what a current loop costs

A layout rule says "keep the loop small" and "one capacitor for each supply pin". It doesn't say whether this loop is small enough, which capacitor does the work or which one can go. Use the [alternating-current solver](https://github.com/octoco-ltd/board-solvers) on the saved board to get the resistance and inductance of a loop, the current in each capacitor, how close the return current stays to its track and which change helps most.

Use it for the switching loop of a converter, the supply pins of a processor or radio, a clock that crosses a slot or changes layers, a coil drawn on the board and two tracks that may disturb each other. For the voltage lost at steady current, use the [direct-current check](COPPER.md).

## Write the question

Follow the current once round: what drives it, then every part it passes on its way back. Look up each part in the [SheetsData](https://sheetsdata.com) datasheet or the original document, and record the page.

```
pin             on
hertz           1e5 to 1e8
U3.5   U3.8     amps    1
C7.1   C7.2     farads  6e-8   ohms 0.01   henries 5e-10
C1.1   C1.2     farads  4e-6   ohms 0.005  henries 8e-10
U5.1   U5.3     amps    0
limit U3.5 U3.8 dip 0.05 jump 2
switching       4e5
```

- `amps` is what drives the loop. With 1 A every voltage in the answer is also an impedance. `amps 0` measures between two pins without loading them.
- `farads` needs the capacitance **at the working voltage**. A small ceramic capacitor can lose half of its value or more, so read the bias curve. Give its series resistance and inductance as well. Without them the solver takes an ideal part, and the resonances come out wrong.
- Write a closed switch or a conducting diode as `ohms`. A buck converter's critical loop runs from the input capacitor through both switches.
- `hertz` runs from the slowest to the fastest thing that matters. For an edge or a load step that takes `t` seconds, go up to `0.35 / t`. The solver covers boards much smaller than the wavelength, and says so when the pins lie too far apart.
- `limit` with `dip` and `jump` is the target impedance: the allowed voltage dip divided by the load step. Use the load's minimum voltage from its datasheet, less the regulator's tolerance and the loss at steady current.
- `switching` is a converter's frequency. The solver then says whether it, or a multiple, falls on a peak.

## Run it

```sh
git clone https://github.com/octoco-ltd/board-solvers && cd board-solvers && mkdir -p build
tools/ftlc-latest.sh && tools/ftlc -O3 -o build/ac src/ac.cpp
build/ac ../board.kicad_pcb ../question.txt --check
build/ac ../board.kicad_pcb ../question.txt --change --answer answer.json --picture loop.html
```

Run `--check` first. It solves nothing and lists what it read, what it takes for granted, which pins are missing and about how long the answer will take. Refill and save the zones before that, as for [direct current](COPPER.md).

The program ends with 0 when every limit is kept, 1 when it can't answer, 2 when it was called in a wrong way and 3 when a limit is broken or too close to tell. Only 0 with a limit in the question is a pass. It answers `can't tell` when a zone of your nets has no fill, or when the pins lie more than a tenth of a wavelength apart: repair the file or ask for lower frequencies. `--anyway` gives the number all the same. Use it only when you know why it can't be trusted, and say so beside the result.

## Read the answer

- `means` repeats your question in the solver's words: out of which net the current is taken and into which it comes back. Compare it with the schematic before you use a number. `Odd` marks what may be a slip: milliamps written as amps, a load given twice, a `+` that joins two nets.
- `limit` gives the largest impedance between the lowest and the highest frequency, and the room that is left. `can't tell` means that the limit lies within the calculation's own error: run it again with `--certain 0.5`, or treat it as broken. `over` names the frequencies where it is too much. `peak` names the two parts that swing against each other there. To lower a peak between a large and a small capacitor, add one with a value between them or one with more series resistance. More of the smallest value moves the peak and can raise it.
- One load step stays within the dip when the limit is kept. Steps that repeat at the worst moment can go up to 1.5 times as far, so leave that room for a load that switches in a steady beat.
- `seen` gives the resistance and inductance of the loop. Multiply the inductance of a switching loop by the current edge in A/s for the voltage spike, and compare it with the switch's rating.
- `part` gives the current in each capacitor, and how far off that can be. Compare the ripple current with its rating, at the ripple's real size.
- `change` says what a second capacitor or via of the same kind would bring, and what happens without it. `spare` names the parts that hardly matter. Take one out only after checking every frequency, every load state and what the chip's maker requires.
- `back` says how close to the track the return current stays. Tens of millimetres mean that it goes round something. Look at `loop.html` to see what.
- `off by at most` is the calculation's own error. It leaves out the parts' values, the laminate and the copper's tolerance. Pass it on with the number.

For a circuit simulation, `--network board.sub` writes the copper between all pins of the question as a SPICE subcircuit.

## Scope

No waves, no antennas and no radiated emission: a small loop is necessary for those, and this doesn't show that it is enough. Rough copper adds 10 to 50% to the resistance at 100 MHz. Check the first board with a network analyzer or with a load step, at the same pins that the question names.
