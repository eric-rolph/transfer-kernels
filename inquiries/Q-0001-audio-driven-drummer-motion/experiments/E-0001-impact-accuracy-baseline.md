---
id: E-0001
kind: experiment
status: planned
related: [Q-0001, S-0001, K-0001, K-0004, I-0001]
tags: [sports, ablation, contact, evaluation]
---

# Does direct racket supervision reduce contact misses?

## Hypothesis

On held-out ball trajectories, a matched motion model with an auxiliary task-space racket objective will reduce median contact miss distance by at least 30% relative to a joint-rotation-only model while keeping the global pose-quality guardrail within the pre-declared non-inferiority margin.

The 30% threshold is a planning value and must be revised from pilot variance before the confirmatory run.

## Baseline

A trajectory-conditioned generative motion model trained on joint rotations, using the same architecture, data splits, conditioning, optimizer budget, and random seeds as the intervention.

## Intervention

Add direct supervision around the contact window for:

- racket sweet-spot Cartesian position;
- racket-face orientation;
- optionally, contact-time alignment if it is not fixed by conditioning.

Tune loss weights on validation data only.

## Data

- Licensed synchronized clips containing articulated body motion, full racket pose, and ball trajectory.
- Split by performer and trajectory family to reduce identity and near-duplicate leakage.
- Include both static-target drills and moving-ball rallies for the analogy-break test.
- Record sensor accuracy and contact-label uncertainty.

## Metrics and threshold

- **Primary metric:** median minimum distance between racket sweet spot and ball center in the intended contact window; lower is better.
- **Decision threshold:** at least 30% relative reduction versus baseline with a pre-declared uncertainty interval excluding no improvement.
- **Orientation metric:** racket-face angular error at closest approach.
- **Temporal metric:** absolute intended-versus-generated contact-time error.
- **Global guardrails:** pose-distribution distance, joint-limit violations, peak joint acceleration, and blinded motion preference.
- **Analogy-break comparison:** effect size in static-target versus moving-ball subsets.

## Protocol

1. Freeze inclusion rules, splits, metrics, and non-inferiority margins.
2. Train baseline and intervention across the same seeds and compute budget.
3. Select checkpoints using the same validation procedure.
4. Evaluate once on the held-out test set.
5. Report paired per-clip differences, uncertainty intervals, and subgroup results.
6. Inspect the worst contact and worst guardrail failures without removing them.
7. Compare static-target and moving-ball effects to determine whether dynamics break the transfer.

## Confounds and safeguards

- A baseline with implicit task-space supervision would make the comparison invalid.
- Contact labels and ball tracking error may be the same scale as the intended improvement.
- Extra loss terms can increase effective tuning effort; match search budgets.
- A better contact metric can hide biomechanically implausible motion; guardrails are mandatory.
- Dataset consent and licensing must cover model training and generated samples.

## Decision

**Status:** Not run

- **Supported if:** the primary threshold is met, global guardrails remain non-inferior, and moving-ball clips retain a meaningful effect.
- **Rejected if:** contact accuracy does not improve under a sensitive measurement or improves only by violating guardrails.
- **Inconclusive if:** tracking noise, sample size, baseline mismatch, or wide uncertainty prevents either decision.

## Results

No results yet. Do not use `[result]` claims for this experiment until artifacts and analysis are linked here.
