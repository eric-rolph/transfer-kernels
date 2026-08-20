# Record format

Each inquiry is a small evidence graph expressed as Markdown. Stable IDs make the graph navigable even when filenames become more descriptive.

## Front matter

Curated records begin with minimal YAML front matter:

```yaml
---
id: I-0001
kind: concept
status: candidate
related: [Q-0001, S-0001, K-0001]
tags: [sports, motion, precision]
---
```

The validator accepts a deliberately small YAML subset so the repository has no runtime dependencies.

## Record kinds and IDs

| Prefix | Kind | Purpose |
| --- | --- | --- |
| `Q-` | `inquiry` | Seed question, scope, and decision context |
| `S-` | `source` | Citation, evidence locations, claims, and limits |
| `K-` | `kernel` | Domain-neutral causal pattern |
| `I-` | `concept` | A kernel mapped into a target setting |
| `E-` | `experiment` | Falsifiable test and result |
| `Y-` | `synthesis` | Portfolio ranking, rejections, and next steps |

Use four digits within an inquiry. IDs are stable and repository-wide unique.

## Status vocabulary

Available statuses are:

`draft`, `active`, `candidate`, `shortlisted`, `planned`, `running`, `supported`, `rejected`, `inconclusive`, and `archived`.

Typical lifecycles:

```text
inquiry:    draft → active → archived
kernel:     draft → candidate → supported | rejected
concept:    draft → candidate → shortlisted → supported | rejected | inconclusive
experiment: planned → running → supported | rejected | inconclusive
```

## Claim classes

Prefix substantive claims with one of:

- `[sourced]` — direct support exists at a cited evidence location;
- `[interpretation]` — a reasoned abstraction from one or more sources;
- `[transfer-hypothesis]` — a proposal about another domain;
- `[result]` — an experiment produced the observation.

Do not use `[sourced]` for a cross-domain conclusion unless the cited source actually studied that domain.

## Relationships

Put IDs of direct dependencies in `related`. Also link records in prose when that helps a reader. A concept normally relates to its inquiry, at least one source, and at least one kernel. An experiment normally relates to the concept it tests.

## Required content

| Kind | Required headings |
| --- | --- |
| Inquiry | Question, Scope, Desired output, Sources |
| Source | Citation, Evidence ledger, Limitations |
| Kernel | Kernel statement, Causal logic, Invariants, Boundary conditions, Transfer prompts |
| Concept | Hypothesis, Structural mapping, Assumptions, Analogy-break test, Smallest experiment, Scorecard |
| Experiment | Hypothesis, Baseline, Intervention, Metrics and threshold, Protocol, Decision |
| Synthesis | Portfolio, Rejections, Reusable learning, Next steps |

Templates contain the full recommended structure.

## Promotion to the catalog

Keep newly extracted kernels inside their inquiry. Copy a kernel into `catalog/` only when:

1. it appears with meaningful structural fit in at least two inquiries; or
2. an experiment isolates and supports its predicted effect.

The catalog entry must link back to every supporting inquiry and preserve known failure conditions.
