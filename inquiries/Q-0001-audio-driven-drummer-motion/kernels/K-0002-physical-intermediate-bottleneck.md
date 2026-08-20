---
id: K-0002
kind: kernel
status: candidate
related: [Q-0001, S-0001]
tags: [inverse-use, bottleneck, interpretability]
---

# Physical intermediate bottleneck

## Kernel statement

> When direct inference from a noisy signal to discrete symbols is ambiguous, infer an intermediate physical process first and decode symbols from that process, because physical structure can suppress implausible interpretations and expose event geometry, provided the intermediate estimate preserves target information with sufficient accuracy.

## Causal logic

1. [sourced] The source describes drum audio as noisy and ambiguous for direct transcription (§5.3).
2. [sourced] Its proof-of-concept first generates continuous motion and then detects discrete MIDI events from motion (§5.3).
3. [interpretation] The intermediate motion acts as an interpretable physical bottleneck that narrows the space of plausible event sequences.
4. [transfer-hypothesis] Where signal ambiguity has a constrained physical cause, a two-step pipeline may improve event accuracy or debuggability over direct inference.

## Invariants

- A noisy observation is caused by a structured physical process.
- The desired symbols correspond to identifiable states or events in that process.
- The intermediate process can be estimated without erasing target information.

## Configurable variables

- Observation modality
- Physical or geometric intermediate representation
- Discrete decoder and event detector
- Whether the intermediate is learned, simulated, or measured

## Boundary conditions

- Intermediate error can compound; the extra stage is harmful if it is less identifiable than the final symbols.
- The bottleneck must exclude nuisance information without excluding task-relevant information.
- Preliminary source results do not establish transfer to other modalities.

## Evidence

- [S-0001, C-005](../sources/S-0001-generalized-audio-driven-drummer-motion.md#evidence-ledger)
- Source paper §5.3 and Appendix D

## Transfer prompts

- What physical process must have occurred to produce the observation?
- Which intermediate variables make impossible outputs visibly impossible?
- Can the target event be detected more reliably from the intermediate than from the raw signal?
- How will end-to-end and two-stage error be compared?

## Promotion status

Candidate. The source reports a proof-of-concept; broader causal support remains open.
