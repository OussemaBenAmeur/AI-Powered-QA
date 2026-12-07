# Presenter guide — the AI-assisted QA workflow

## What to say

“We have an existing regression suite. The assistant looks for missing checks, proposes tests,
validates them, and measures what they add. We compare the suite before and after assistance.”

## Launch

```bash
./demo.sh
```

Press Enter to advance. Use `./demo.sh --auto` without pauses. For a predictable presentation without
new model generation, run `./demo.sh --replay` or name a specific archived QA run after `--replay`.
A replay reruns the browsers and defect evaluation; it does not invent or regenerate AI tests.

The script starts Ollama if needed, prepares Chromium, shows the app automatically and stops the
temporary services it owns on exit or Ctrl+C. Existing services are left running.

## The workflow to explain

1. **Show GestStock.** The browser demonstrates login, product operations, search and validation.
2. **Audit the existing suite.** All ten tests must pass. Show the real uncovered V8 blocks.
3. **Read the AI's proposals.** Each proposal identifies a missing check, requirements, steps and an oracle.
4. **Validate candidates.** Three fresh-browser runs must pass. A failing proposal gets one correction;
   a second failure is rejected. The existing suite is never edited.
5. **Evaluate after freezing.** Thirteen seeded defects are built only after generation has finished.
   The model has never seen their code or their evaluation results. A witness test validates each defect.
6. **Read the before/after report.** Compare additional defects detected, retained/rejected tests,
   mutation score, V8 block coverage and measured model cost.

## Questions a professor may ask

- **Why is this useful?** It adds an auditable improvement loop to an existing QA process.
- **What is the AI responsible for?** Identifying missing scenarios, proposing oracles, writing tests and
  attempting one repair. Deterministic tooling executes, filters and measures them.
- **Are retained tests automatically trustworthy?** No. Three successes filter unstable/incorrect code,
  but the expected behavior still needs human review.
- **Why mutation testing?** It checks whether assertions reveal behavioral changes. A passing test or
  high code coverage alone does not establish this.
- **Is the evaluation universal?** No. The defects are synthetic and specific to this app. Repeating
  with more models, seeds and applications is future work.
- **What if the gain is zero?** Report it. The gate still prevents failing candidates from entering the
  suite. Do not present a selected positive run as a guarantee.
- **What happened to the original comparison?** Its measurements and scripts are archived. They are
  not the results of this revised workflow.

The five-slide presentation contains the objective, workflow, measured before/after results and
limitations. The demo instructions stay in this guide, not in a presentation slide.
