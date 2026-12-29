## 1

**400 mAh falls short.** At 4 V, battery current is 3 × load current ÷ (4 × efficiency) + 0.10 mA, counting converter overhead once. That gives 30.10 mA for 2 s and 0.85 mA for 8 s. The [time-weighted mean](https://www.ti.com/lit/an/slva740a/slva740a.pdf) is 6.70 mA.

48 h requires 321.6 mAh usable or **402 mAh nominal** at 80% utilization. The proposed pack supplies 320 mAh usable, about 47.76 h. Choose a larger pack with margin.

Verify the pack and protection circuit sustain 30.10 mA for 2 s every 10 s. Measure voltage sag and switching peaks at cold end of discharge against converter cutoff and current limits. Peak capability remains unverified.

## 2

**No.** Mean cell current is (59 × 0.05 + 1 × 90) ÷ 60 = 1.549 mA. The 96 h target needs 148.72 mAh. With 180 mAh usable, charge alone predicts 116.2 h.

At cold end of life, the pulse pulls the input to 2.7 − 0.090 × 6 = **2.16 V**, 140 mV below shutdown. At 90 mA, total resistance must stay below 4.44 Ω for margin.

Replay the minute cycle with a 2.7 V source and 6 Ω total series resistance. Scope input voltage, current and reset through each pulse. Repeat a 96 h run with cold, aged cells and production wiring. Require uninterrupted operation and voltage above cutoff. See [pulse testing, p. 7](https://energizer.com/wp-content/uploads/2024/05/alkaline_appman.pdf).
