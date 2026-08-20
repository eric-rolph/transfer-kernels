# Contributing

Transfer Kernels welcomes new inquiries, corrections, experiments, and improvements to the method.

## Choose the right contribution

- Start an issue for a seed question, source correction, or bounded framework change.
- Open a pull request when you have curated records to add or revise.
- Keep exploratory ideas inside an inquiry until their evidence and mappings are reviewable.

## Requirements

1. Use stable record IDs and the documented front matter.
2. Label substantive claims by evidence class.
3. Give every `[sourced]` claim a citation and evidence location.
4. State where a source–target analogy breaks.
5. Include a metric and smallest experiment for shortlisted concepts.
6. Preserve rejected ideas and reasons when they teach a useful boundary.
7. Avoid copying source text beyond brief, attributed excerpts; prefer original summaries.

## Local checks

```shell
python scripts/validate.py
python -m unittest discover -s tests
```

## Pull requests

Keep a pull request focused on one inquiry or one framework change. In the description, identify:

- records added or changed;
- new sourced claims;
- new interpretations or transfer hypotheses;
- the most important uncertainty;
- validation results.

By contributing, you agree that your contribution is licensed under the repository's MIT License.
