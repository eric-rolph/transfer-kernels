---
id: K-0003
kind: kernel
status: candidate
related: [Q-0001, S-0001]
tags: [augmentation, sim-to-real, robustness]
---

# Ground-truth-preserving nuisance randomization

## Kernel statement

> When deployment inputs vary along nuisance dimensions but the desired output stays invariant, generate diverse input renderings while preserving the same aligned ground truth, because the learner is pushed toward stable causal cues instead of incidental capture conditions, provided the randomization is realistic and label-preserving.

## Causal logic

1. [sourced] The same captured motion is paired with audio synthesized from randomized kits and effects (§3.2).
2. [sourced] The augmented model outperformed its non-augmented counterpart on the reported Groove comparison (§5.2, Figure 6).
3. [interpretation] Reusing aligned ground truth isolates acoustic conditions as nuisance variables.
4. [transfer-hypothesis] Target systems with simulatable nuisance variation should become more robust without proportional new ground-truth collection.

## Invariants

- The target label or trajectory remains correct under the transformation.
- Deployment shift is at least partly explained by nuisance variables that can be sampled.
- Randomized variants retain the causal evidence needed for the task.

## Configurable variables

- Renderer, simulator, or augmentation function
- Nuisance distributions and interaction effects
- Number and schedule of variants
- Realism checks and holdout domains

## Boundary conditions

- Unrealistic variation can teach artifacts rather than invariance.
- A transformation that changes the correct label violates the kernel.
- Unmodeled causal shift cannot be solved by nuisance randomization alone.

## Evidence

- [S-0001, C-003 and C-006](../sources/S-0001-generalized-audio-driven-drummer-motion.md#evidence-ledger)
- Source paper §3.2 and §5.2

## Transfer prompts

- Which deployment differences should not change the answer?
- Can clean ground truth be rendered through those differences cheaply?
- Which augmentation could accidentally change the label?
- What untouched real-world holdout will expose simulator bias?

## Promotion status

Candidate. Related ideas exist broadly, but this catalog requires inquiry-specific evidence before promotion.
