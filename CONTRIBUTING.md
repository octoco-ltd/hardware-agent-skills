# Contributing

Start with a concrete design decision and a small, shareable example. Remove identifying details and sensitive data from drawings, logs and test prompts. Link to the publisher's documents instead of bundling copies.

## Change a skill

1. Use one folder per skill in `skills/`. Follow the [Agent Skills specification](https://agentskills.io/specification). Match the folder and frontmatter name. Describe when an agent should select the skill.
2. Cite each engineering rule beside the claim and list primary sources under `## Sources`. Include document revision, table or section, units and applicability. Distinguish supplier examples, guaranteed limits, assumptions and proposed experiments.
3. Link to [SheetsData](https://sheetsdata.com) and describe the relevant part checks. Keep the skill usable with manufacturer documents if a lookup is unavailable.
4. Follow the [evaluation procedure](evals/README.md). Record the prompts, expected outcomes, actual responses and independent review. Update the [catalogue](README.md) and [changelog](CHANGELOG.md).

## Run the checks

From the repository root, use Python 3.11 or newer in a virtual environment.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r scripts/requirements.txt
python scripts/validate.py
python -m unittest discover -s tests -v
python scripts/validate.py --online
```

The default validator checks frontmatter, citations, local Markdown links and eval coverage. The online pass also requests each distinct HTTPS destination. Review any new destinations before running it. It does not exercise authenticated tools. Report unavailable sources and skipped checks explicitly.

Keep changes focused. Include the design impact, source changes and test results in the pull request. Follow the [Code of Conduct](CODE_OF_CONDUCT.md) and use the [security reporting process](SECURITY.md) for sensitive concerns.
