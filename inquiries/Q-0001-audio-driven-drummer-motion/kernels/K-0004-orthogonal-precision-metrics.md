---
id: K-0004
kind: kernel
status: candidate
related: [Q-0001, S-0001]
tags: [evaluation, spatial, temporal, events]
---

# Orthogonal precision metrics

## Kernel statement

> When an aggregate quality score can hide distinct task-critical failures, measure orthogonal event dimensions separately and anchor them to causal events, because diagnosis and model selection require knowing how a result failed, provided each metric is sensitive to meaningful error and robust to recording noise.

## Causal logic

1. [sourced] The source identifies correct location and correct timing as separate requirements (§4).
2. [sourced] It evaluates contact location with impact point deviation and audio–motion timing with PAS (§4.1–4.2).
3. [interpretation] Separating these dimensions makes spatial drift distinguishable from temporal misalignment.
4. [transfer-hypothesis] Contact-critical systems evaluated on orthogonal dimensions should support clearer diagnosis and safer model selection than a single realism score.

## Invariants

- Multiple failure dimensions matter independently to task success.
- Events or targets can be localized in each relevant dimension.
- One metric can remain good while another becomes unacceptable.

## Configurable variables

- Spatial, temporal, semantic, force, or safety dimensions
- Hard thresholds versus soft correspondence kernels
- Event extraction and noise correction
- Aggregation and reporting conventions

## Boundary conditions

- Metrics must correlate with meaningful downstream or perceptual outcomes.
- Event detectors can inject their own noise and bias.
- Independent reporting does not remove the need for global quality assessment.

## Evidence

- [S-0001, C-004](../sources/S-0001-generalized-audio-driven-drummer-motion.md#evidence-ledger)
- Source paper §4 and Appendices B–C

## Transfer prompts

- Which two failures are currently collapsed into one score?
- What causal event anchors each measurement?
- Can a random or jittery output game the metric?
- Which threshold corresponds to a user-visible or safety-relevant failure?

## Promotion status

Candidate. The drummer-motion evidence is direct; other domains need their own validation.
