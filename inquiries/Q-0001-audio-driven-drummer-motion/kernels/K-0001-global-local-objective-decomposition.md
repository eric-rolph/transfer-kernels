---
id: K-0001
kind: kernel
status: candidate
related: [Q-0001, S-0001, I-0001, E-0001]
tags: [multi-objective, representation, precision]
---

# Global–local objective decomposition

## Kernel statement

> When an output must be globally coherent while sparse endpoints require much higher precision, supervise each objective in a representation matched to its error geometry, because uniform errors can amplify along the path to the precision-critical endpoint, provided the objectives can be reconciled into one valid output.

## Causal logic

1. [sourced] In the source, rotation-only supervision preserves skeletal structure but propagates error through the kinematic chain (§3.5).
2. [sourced] Direct Cartesian supervision is added for stick tips while rotational supervision remains for body and stick orientation (§3.1 and §3.5).
3. [interpretation] The split gives the model a short error path to the contact-critical variable without discarding a representation suited to global integrity.
4. [transfer-hypothesis] A structurally similar target should show lower endpoint error at comparable global-quality scores than a uniform-objective baseline.

## Invariants

- A global validity or plausibility objective exists.
- A sparse local variable dominates task success.
- Error in the global representation can accumulate or be diluted before reaching that variable.
- Both objectives can be measured and reconciled.

## Configurable variables

- Global and local representations
- Loss functions and relative weights
- Endpoint, contact surface, or critical event
- Reconciliation or constraint method

## Boundary conditions

- The local target must be observable or derivable during training.
- Improving local accuracy must not make the global output invalid.
- The approach may fail when every output element is equally precision-critical or when objectives are irreducibly contradictory.

## Evidence

- [S-0001, C-002](../sources/S-0001-generalized-audio-driven-drummer-motion.md#evidence-ledger)
- Source paper §3.5, Figure 3, and Table 1

## Transfer prompts

- Which small subset of variables determines whether the task actually succeeds?
- Where does a globally convenient representation hide or amplify local error?
- Can the critical endpoint be supervised or constrained directly?
- What global-quality guardrail prevents precision from producing unnatural output?

## Promotion status

Candidate. The source supports the mechanism for drummer motion; target-domain support is still required.
