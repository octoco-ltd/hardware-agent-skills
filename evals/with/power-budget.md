## 1

**No.** Under the supplied 4 V model, the recorder needs **402 mAh nominal** before adding design margin. Treat all supplied inputs as assumptions pending measurement.

| Time per 10 s | 3 V rail | Efficiency | Cell current |
|---|---|---|---|
| 2 s | 30 mA | 75% | 30.10 mA |
| 8 s | 0.50 mA | 50% | 0.85 mA |

Each cell current equals rail power divided by 4 V and efficiency, plus 0.10 mA once. Converter overhead is included. The weighted mean is 6.70 mA. Over 48 h that requires 321.6 mAh usable. At 80%, the 400 mAh pack supplies 320 mAh, lasting **47.76 h**, about 14 minutes short. [Load §§1–2] [Charge §5.5]

The modelled peak is 30.10 mA for 2 s every 10 s. Pulse capability remains open. Check cell, protection, connector and converter limits. Scope current, cell voltage, regulator input and reset during startup and pulses on cold, depleted packs. Verify actual losses and runtime to cutoff. [Charge §§5.3–5.5] [Cell pp. 7–11]

## 2

**Do not promise 96 h.** The cold pulse fails the voltage check. Treat the supplied profile and cold parameters as assumptions pending verification.

| Time per minute | Total cell current |
|---|---|
| 59 s | 0.05 mA |
| 1 s | 90 mA |

The mean is 1.5492 mA. Running 96 h requires **148.72 mAh usable**. The 180 mAh already accounts for usability, giving 116.19 h by charge alone, a 20.19 h surplus. Nominal sizing requires the usable fraction. [Charge §5.5]

If 6 Ω applies to the full pulse, the input falls to 2.7 − 0.090 × 6 = **2.16 V**, 0.14 V below shutdown. That flags possible early cutoff without predicting its timing. [Cell pp. 7–10, resistive model only]

Run the exact cycle on representative aged packs at the rated cold limit. Scope current, cell and input voltages, and reset together through startup and pulses near depletion. Record minima and time to first shutdown. Check protection limits and verify the claimed usable capacity at this cutoff and temperature. [Charge §§5.3–5.5] [Cell pp. 9–11]
