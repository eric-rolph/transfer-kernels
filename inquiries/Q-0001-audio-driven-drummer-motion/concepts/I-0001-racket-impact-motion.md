---
id: I-0001
kind: concept
status: shortlisted
related: [Q-0001, S-0001, K-0001, K-0004, E-0001]
tags: [sports, motion-synthesis, contact]
---

# Contact-precise racket motion synthesis

## Hypothesis

[transfer-hypothesis] For trajectory-conditioned racket-sport animation, supervising the racket sweet spot directly in task space alongside a joint-space global-motion objective will reduce contact misses relative to a joint-rotation-only baseline without materially degrading pose plausibility.

This is a mechanism-transfer hypothesis derived from K-0001, not a claim made or tested by the drummer-motion source.

## Structural mapping

| Source role | Target role | Why structurally equivalent | Important mismatch | Observable metric |
| --- | --- | --- | --- | --- |
| Articulated drummer body | Articulated athlete body | Both require globally plausible coordinated motion | Athlete root translation and balance vary more | Pose error or perceptual preference |
| Stick-tip Cartesian position | Racket sweet-spot pose | A distal tool location determines contact success | Racket orientation and swept area matter, not point position alone | Point/pose distance at contact |
| Fixed drum surface | Predicted ball-contact volume | Both define a sparse spatial target | The ball target moves and has uncertainty | Minimum sweet-spot-to-ball distance |
| Audio onset | Desired impact time | Both anchor a narrow event window | Ball flight and player response are coupled | Contact-time error |
| Rotation-only loss | Joint-space-only motion loss | Both can hide accumulated distal error | Sports baselines may already use task-space constraints | Improvement over a matched baseline |

## Expected value

- **User:** game, VFX, and sports-simulation animation teams.
- **Decision or job:** synthesize diverse swings that actually meet an incoming ball trajectory.
- **Expected advantage:** fewer visibly missed contacts and less manual cleanup while retaining natural motion variation.

## Assumptions

- A dataset provides synchronized athlete skeletons, racket pose, and ball trajectories.
- The baseline does not already enforce an equivalent task-space contact constraint.
- Contact events can be identified with enough temporal precision.
- A suitable global-quality metric or blinded perceptual review can detect unnatural compensations.

## Analogy-break test

The drum target is fixed, while the ball and racket are both dynamic and collision-coupled. Test a static-target ablation and a moving-ball condition. If the dual objective improves only the static condition, the source kernel does not transfer without a dynamics-aware extension.

## Failure modes and safeguards

- The model may “snap” the wrist or violate joint limits to hit the ball; monitor joint velocity, acceleration, and limit violations.
- A point-only racket target may produce the wrong face orientation; supervise or evaluate full racket pose.
- Dataset licensing and athlete consent must permit model training and generated reuse.
- This concept is for animation and analysis, not unsupervised coaching or injury advice.

## Smallest experiment

Train matched small models on the same swing clips:

- **Baseline:** joint rotations only.
- **Intervention:** the same architecture plus a weighted task-space loss on racket sweet-spot position and face orientation around contact.

Evaluate held-out ball trajectories with contact miss distance as the primary metric and pose plausibility as a guardrail. See [E-0001](../experiments/E-0001-impact-accuracy-baseline.md).

## Scorecard

| Dimension | Score (0–3) | Evidence |
| --- | ---: | --- |
| Source fidelity | 3 | The originating loss and result are precisely located; this target claim is labeled as a hypothesis. |
| Mechanism clarity | 3 | Global and endpoint objectives, error path, boundary, and prediction are explicit. |
| Structural fit | 2 | Contact-critical distal tooling maps well, but moving collision dynamics are a material mismatch. |
| Expected value | 3 | Contact failure is visible and expensive to repair in animation workflows. |
| Feasibility | 2 | A small comparison is straightforward if synchronized racket/ball data is available. |
| Testability | 3 | Matched baseline, primary metric, guardrail, and break-condition ablation are defined. |
| Risk stewardship | 2 | Main data and biomechanical risks are named; target-user review is still needed. |
| **Total** | **18/21** | Passes every gate. |

## Decision

Shortlist as the worked example and run E-0001 only after confirming a licensed dataset and a baseline that does not already encode equivalent task-space supervision.
