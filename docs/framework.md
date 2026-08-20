# The KERNEL framework

KERNEL is a repeatable process for extracting causal ideas from source material and testing whether they transfer to a different problem.

It is designed to resist three common failures:

1. copying domain-specific implementation details without understanding why they worked;
2. treating plausible analogies as evidence;
3. generating a long list of ideas without a path to falsification.

## 1. K — Keep the seed bounded

Write the inquiry before exploring solutions.

Capture:

- the exact question;
- the source artifacts and why they were chosen;
- the intended audience and decision;
- desired idea types, such as applications, architectures, workflows, metrics, or datasets;
- excluded domains, constraints, and evidence standard;
- what a useful answer would enable.

A bounded seed is not a narrow imagination. It is a stable reference point that makes later divergence visible.

**Exit condition:** another contributor can tell which ideas answer the question and which merely orbit it.

## 2. E — Extract the source anatomy

Describe how the source works before abstracting it.

| Part | Prompt |
| --- | --- |
| Problem tension | Which desirable outcomes compete? |
| Inputs and outputs | What is observed, predicted, changed, or decided? |
| Mechanism | What causal intervention addresses the tension? |
| Representation | Which variables or intermediate forms make the problem tractable? |
| Data strategy | How is coverage, realism, or generalization obtained? |
| Evaluation | Which dimensions are measured separately, and why? |
| Failure modes | What breaks in the baseline or proposed method? |
| Boundary conditions | What assumptions limit the result? |

Attach evidence locations to source-backed claims. A URL alone is provenance, not evidence: add a section, figure, page, timestamp, dataset row, or quoted identifier that lets another person verify the claim.

**Exit condition:** every important claim is labeled and every sourced claim has a checkable location.

## 3. R — Reduce to transfer kernels

A transfer kernel is a domain-neutral causal pattern, not a catchy theme.

Use this statement form:

> When **[context or competing constraints]**, use **[mechanism]** to improve **[outcome]**, because **[causal reason]**, provided **[boundary conditions]**.

For each proposed kernel, separate:

- **invariants** — roles, relationships, or constraints that must remain true;
- **variables** — implementation details that may change by domain;
- **causal claim** — why the mechanism should affect the outcome;
- **break conditions** — circumstances in which the kernel should not transfer;
- **observable prediction** — what should change if the kernel is valid.

### Kernel quality test

A kernel is ready for transfer only if it passes all four checks:

1. **Removal:** domain nouns can be replaced without destroying the causal statement.
2. **Mechanism:** the statement explains more than resemblance.
3. **Boundary:** it names a condition under which it should fail.
4. **Measurement:** it predicts an observable difference.

**Exit condition:** at least one kernel passes the quality test.

## 4. N — Navigate and recombine

Generate candidates by crossing kernels with both target domains and transfer lenses.

### Transfer lenses

| Lens | What to transfer |
| --- | --- |
| Mechanism | Objective decomposition, feedback, control, search, or optimization strategy |
| Application | The same causal pattern in a different user problem |
| Representation | A bottleneck, coordinate system, latent variable, or symbolic form |
| Inverse use | Turn an output or intermediate state into a measurement or transcription |
| Data strategy | Augmentation, randomization, sampling, or alignment practice |
| Evaluation | Separate metrics for dimensions hidden by one aggregate score |

### Structural mapping

For each candidate, fill a mapping table:

| Source role | Target role | Why structurally equivalent | Important mismatch | Observable metric |
| --- | --- | --- | --- | --- |

The **important mismatch** column is mandatory. If no mismatch is visible, the analogy has probably not been challenged enough.

Prefer portfolio diversity over a dozen near-duplicates. Cluster candidates by kernel, target user, and experiment type, then retain representatives from distinct clusters.

**Exit condition:** each concept identifies a kernel, a structural mapping, a break test, and a possible metric.

## 5. E — Evaluate

Score concepts from 0–3 on:

- source fidelity;
- mechanism clarity;
- structural fit;
- expected value;
- feasibility;
- testability;
- risk stewardship.

Source fidelity, structural fit, and testability are gates. A zero on any gate means **do not shortlist**, regardless of total. See the [rubric](rubric.md) for anchors and decision bands.

Evaluation is comparative, not decorative. Record rejected candidates and the reason for rejection; they are evidence about the framework's boundaries.

**Exit condition:** a diverse shortlist has explicit scores, objections, and a reason for its ordering.

## 6. L — Launch the smallest falsifiable test

Convert the leading concept into an experiment before expanding the implementation.

Specify:

- hypothesis;
- baseline and intervention;
- data or participants;
- primary metric and decision threshold;
- confounds and safety constraints;
- expected failure signature;
- supported, rejected, or inconclusive decision rule.

The smallest test should distinguish the transferred mechanism from a simpler explanation. A prototype that only demonstrates that something can be built is not yet a kernel test.

After the test:

1. label observations as `[result]`;
2. update the concept status;
3. revise or narrow the kernel's boundary conditions;
4. promote a kernel to `catalog/` only after it appears in more than one inquiry or has direct experimental support.

**Exit condition:** the result changes confidence in the kernel or concept.

## Working modes

### Solo analysis

Use one inquiry directory and complete the records in sequence. Stop after the transfer matrix if the goal is exploration rather than selection.

### Group workshop

Assign separate people to source anatomy, kernel extraction, adversarial mapping, and experiment design. Merge only after each group has written its assumptions.

### Human–AI collaboration

Let AI expand candidates and challenge mappings, but keep evidence verification and consequential decisions assigned to a named human. Require claim labels in prompts and outputs.

## Anti-patterns

- **Noun swapping:** replacing “drumstick” with “racket” without mapping constraints.
- **Architecture worship:** transferring a model family when the useful idea is the loss, representation, or metric.
- **Citation laundering:** citing a source for a cross-domain claim it never made.
- **Metric theater:** inventing a score that cannot affect a decision.
- **List inflation:** rewarding idea count instead of portfolio diversity.
- **Prototype confirmation:** treating a working demo as proof of the causal mechanism.
