# Project instructions — updated scope (8 December 2026)

The user has replaced the original human-versus-LLM comparison with a practical **AI-assisted QA
workflow that strengthens an existing regression suite**. These instructions describe the current
project; do not restore the old comparison as the main objective.

## Academic context

- ENISo, IA3.1; students Oussema Ben Ameur and Yacin Ben Kacem.
- Supervisor: Agnès Ghorbel; module: Test et Validation Logicielle.
- French documentation and presentation, with clear terminology linked to the provided course PDFs.

## Current objective

Build a small, local and reproducible QA assistant for GestStock. It reads requirements, clean
application code, an existing Playwright suite and actual Chromium coverage; proposes missing test
scenarios; generates regression tests; validates candidates three times on the reference app; allows
one repair; and measures **before/after** improvements against evaluation-only defects.

Keep the application and initial ten tests intact. Never allow the model to modify the application
or weaken the existing suite. Record both accepted and rejected candidates, their proposed oracles,
requirements, prompts, responses, input hashes and measured resource usage.

## Evaluation rules

- Freeze candidate tests before building or running the evaluation mutations.
- Never transmit the mutation catalogue, witness tests or evaluation results to the model during
  planning, generation or repair. Only the reference app and reference execution errors are feedback.
- Each mutation needs an independent witness that passes on the reference and fails on that mutation.
- Never count a test that fails on the reference as a valid detector.
- Compare the unchanged initial suite with that same suite plus validated additions.
- Exclude incomplete infrastructure executions from scientific results; report errors honestly.
- Coverage is the union of observed V8 execution ranges, not proof of semantic or oracle adequacy.
- Three successful runs do not constitute human approval. Retained tests still need an oracle review.
- Report actual gains, including zero gains and rejected proposals. Do not tune outputs to a promised score.
- These are synthetic, application-specific defects; no claim of universal model or human superiority.

## Deliverables and constraints

- One-command demo: `./demo.sh`, with `--auto` and archived-test `--replay` modes.
- Python standard library, JavaScript, Playwright and local Ollama. No agent framework, cloud service,
  database or complex infrastructure is needed.
- New runs go into unique `results/qa/` directories; never overwrite original measured archives.
- Preserve `tests/generated/`, `results/results.json`, `results/runs/` and legacy scripts for historical
  reproducibility, clearly labelled as the former experiment.
- The user explicitly wants a concise, professor-facing presentation: **five slides, in French,
  without a demonstration slide**. Load all numeric results from a completed QA run.
- Rebuild both PowerPoint and PDF after presentation changes and inspect the export.
- Never invent measurements, screenshots or claims about course content. Course PDFs are in
  `course material/`; use their actual definitions of oracles, equivalence partitions, boundary values,
  false positives/negatives and regression testing.
