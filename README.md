# Transfer Kernels

[![Validate](https://github.com/eric-rolph/transfer-kernels/actions/workflows/validate.yml/badge.svg)](https://github.com/eric-rolph/transfer-kernels/actions/workflows/validate.yml)

A method for taking an idea that works in one field and finding out whether it could work in another. It is a written guide, a set of Markdown templates, one worked example and two small Python scripts.

You start with one good question and end with a portfolio of traceable, testable ideas. The method is built around a simple distinction:

- A **surface analogy** says two things look alike.
- A **transfer kernel** identifies a causal mechanism that may still work when the domain changes.

For example, in animated drumming, small errors in the body's joints add up until the stick tip misses the drum. One paper tackled that by training on the tip's position directly, as well as on the body. The kernel: when the whole must look right but one point must be exact, give each its own objective. A racket meeting a ball has the same shape, so it is worth testing there.

The repository keeps the full reasoning chain, from source evidence to abstraction, target-domain mapping, critique, and experiment, so a promising idea can be inspected instead of merely admired.

## The KERNEL workflow

| Stage | Question it answers | Main artifact |
| --- | --- | --- |
| **K — Keep bounded** | What are we actually asking, and what is out of scope? | Inquiry brief |
| **E — Extract** | What problem, mechanism, data strategy, and measurements made the source work? | Source anatomy |
| **R — Reduce** | Which causal patterns survive removal of domain-specific details? | Transfer kernels |
| **N — Navigate** | Where else do the same roles, constraints, and failure modes exist? | Transfer matrix and concept cards |
| **E — Evaluate** | Is the mapping structurally sound, useful, measurable, and responsible? | Scorecard and synthesis |
| **L — Launch** | What is the smallest test that could disprove the idea? | Experiment card |

Read the full [framework](docs/framework.md) and [scoring rubric](docs/rubric.md).

## Five-minute start

You need Python 3.10 or newer. There is nothing else to install.

1. Open a **Seed question** issue, or create a local inquiry from your question:

   ```shell
   git clone https://github.com/eric-rolph/transfer-kernels.git
   cd transfer-kernels
   python scripts/new_inquiry.py "What makes a good checklist transferable?"
   ```

   This makes `inquiries/Q-0002-what-makes-a-good-checklist-transferable/README.md` for you to fill in. Copy the other records from [`templates/`](templates/) as you need them.

2. Record the source and classify each claim as `sourced`, `interpretation`, `transfer-hypothesis`, or `result`.
3. Extract at least one transfer kernel using the form:

   > When **[context or tension]**, use **[mechanism]** to improve **[outcome]**, because **[causal reason]**, provided **[boundary conditions]**.

4. Map source roles to target roles and state where the analogy breaks.
5. Score the idea. If source fidelity, structural fit, or testability is zero, do not shortlist it.
6. Define the smallest experiment and its decision threshold before building.
7. Validate the records:

   ```shell
   python scripts/validate.py
   python -m unittest discover -s tests
   ```

## Worked example

The seed inquiry, [What other concepts transfer from precise audio-driven drummer motion?](inquiries/Q-0001-audio-driven-drummer-motion/README.md), starts from Disney Research Studios' 2026 work on generating precise drummer motion from audio.

The example extracts four kernels:

- separate global plausibility from local precision;
- use a physical intermediate representation to constrain ambiguous inference;
- randomize nuisance conditions while preserving aligned ground truth;
- measure spatial and temporal precision independently.

It then maps those kernels across performance animation, sports, tool use, transcription, and sim-to-real learning. One concept, racket-impact motion synthesis, is carried through to an [experiment card](inquiries/Q-0001-audio-driven-drummer-motion/experiments/E-0001-impact-accuracy-baseline.md). That experiment is planned, not yet run, so every mapping here is still a hypothesis.

## Evidence discipline

Every substantive statement should declare what kind of statement it is:

| Label | Meaning |
| --- | --- |
| `[sourced]` | Directly supported by a cited source and evidence location. |
| `[interpretation]` | An abstraction or causal reading inferred from sources. |
| `[transfer-hypothesis]` | A proposed application in another setting; not yet demonstrated. |
| `[result]` | Supported, rejected, or left inconclusive by a recorded experiment. |

These labels prevent an attractive brainstorm from quietly turning into a factual claim.

## Repository map

```text
docs/         Method, rubric, record format, and glossary
inquiries/    One traceable workspace per seed question
catalog/      Kernels supported by more than one inquiry or an experiment (empty so far)
templates/    Copy-ready records
scripts/      Dependency-free scaffolding and validation
tests/        Validator tests
.github/      Intake forms, pull-request checks, and CI
```

See the [record format](docs/record-format.md) before adding an inquiry, and [CONTRIBUTING.md](CONTRIBUTING.md) before promoting a reusable kernel.

## Origin

This repository was prompted by a question about transferable concepts in [Generalized Audio-Driven Synthesis of Precise Drummer Motion](https://arxiv.org/abs/2608.19055) by Iñesta et al. The framework and all cross-domain mappings here are independent interpretations, not claims or endorsements by the paper's authors or Disney Research Studios.

## License

[MIT](LICENSE)
