# Decide whether a deviation matters

Start with what the product must do. A layout example for a fast serial channel can be a useful starting point for a short, slower link. Its dimensions do not automatically carry over. The important questions include how fast the driver edges are, what the return current follows and how much noise and timing margin the receiver has.

1. **Establish applicability.** Use SheetsData to locate the exact variant, then check the source page, revision, drawing view, note and operating conditions. Record the requirement in the manufacturer's words. A different package or unused feature may put a recommendation outside the design. Explain that exclusion once. Check whether a customer, qualification plan or interface specification makes it mandatory.
2. **Classify the limit.** Applicable operating limits, functional guarantees, safety constraints, fabrication floors, isolation and mating requirements are binding. An absolute maximum is a stress boundary. Trace each suggestion in an application note to its failure mechanism. Separate a manufacturer's recommendation from a local routing preference. Keep the original warning visible. Never relax the design rules simply to silence it.
3. **Compare candidates under the same loads.** Include the simplest compliant alternative and state the cost, size, layer or assembly penalty. Check realistic operation and credible extremes separately. Account for production spread, ageing, tolerances and modelling error. Document any impossible combination of extremes before excluding it. Show the minimum margin at the actual pins or interface. A negative margin to a preference can coexist with a positive margin to the requirement.
4. **Judge residual risk.** Describe the effect, exposure, likelihood and evidence for that likelihood. Keep unknown separate from low. A plausible damage path or a credible medium or high likelihood of intermittent operation warrants correction before proceeding with the affected function. Address each consequence separately. An attractive finish cannot offset an unreliable connection. A minor departure in feel may justify a simple comparison of mockups.
5. **Close or limit the deviation.** Record the exact revision, scope, controls, test conditions, sample rationale, pass threshold, stop condition and person making the decision. Prefer the cheapest test capable of changing it. Limit unresolved testing to safe fixtures. Reopen on part, stack, firmware, process or operating changes. Do not repeat an already justified check unless an input changed.

## Two examples

* A rule for a long high-speed pair flags a few millimetres of breakout. Check the actual interface, minimum rise time, propagation time, return discontinuities, receiver margin and connector branches. If margins are demonstrated over tolerance, retain the simpler layer count. Unknown edge rate plus intermittent enumeration warrants investigation even at a low bit rate.
* A stand feels best when lifted vertically. Try common one-handed angles and a credible sideways pull. Rate tip or connector damage separately from a slightly heavier feel. If unplug force exceeds support even vertically, retuning the preferred withdrawal angle cannot solve it.

## Optional consistency check

Use [tradeoff.py](scripts/tradeoff.py) for an independent triage of **deviations only**. The reviewer supplies the judgments. It does not infer probabilities, validate evidence or certify a design. Run `python3 scripts/tradeoff.py review.json` with one or more named records like this illustrative case.

```json
{
  "Guide rounding on a handle mockup": {
    "kind": "preference",
    "impact": "comfort",
    "likelihood": "low",
    "scope": "bench",
    "margin": "bounded",
    "reason": "Use a stock cutter. The radius differs by 0.2 mm on a non-mating face.",
    "evidence": "In this example the minimum hand gap remains 8 mm against a 6 mm goal.",
    "check": "Compare two mockups. Stop if either catches a glove."
  }
}
```

Set `kind` to required, recommendation or preference. Set `impact` to damage (including any safety concern), intermittent, quality (a functional shortfall) or comfort (cosmetic or feel only). Choose high, medium, low or unknown likelihood. Scope is bench or release. For **remaining functional margin** choose bounded (sufficient across the stated range), unknown or violated. Use empty strings for missing evidence or checks. Placeholders such as TBD convey no evidence. Rate the chance of the harmful effect, not the chance of missing a preferred number. Any violation of a mandatory margin must be classified as required. A trial with a missed optional goal is limited to controlled evaluation.

| Output | Action |
|---|---|
| required | Meet the applicable requirement or change the design. |
| hold | Resolve the failure mechanism or missing evidence for that scope. Other independent work may continue. |
| trial | Review a bounded experiment. Use inert surrogates when necessary. Establish test safety independently. |
| accept | A low-risk preference or quality deviation has supporting fields. Review the evidence before accepting that specific deviation. |

A residual intermittent failure can at most qualify for a low-risk controlled trial. Once a test demonstrates the suspected failure does not apply, close that finding in the evidence record. Reassess any remaining consequence. The CLI exits 0 for all accept, 1 for review and 2 for invalid input.
