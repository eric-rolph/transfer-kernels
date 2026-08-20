from __future__ import annotations

import tempfile
import textwrap
import unittest
from pathlib import Path

from scripts.validate import parse_markdown, validate


def _write(path: Path, contents: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(textwrap.dedent(contents).lstrip(), encoding="utf-8")


def _source(record_id: str = "S-0001", status: str = "active") -> str:
    return textwrap.dedent(
        f"""
        ---
        id: {record_id}
        kind: source
        status: {status}
        related: []
        tags: [motion, audio]
        ---
        # Source record

        ## Citation

        [Project page](https://example.test/paper)

        ## Evidence ledger

        - [sourced] The source reports a measurable effect.

        ## Limitations

        Only one setting was evaluated.
        """
    ).lstrip()


def _inquiry(related: str = "[S-0001]", extra: str = "") -> str:
    return textwrap.dedent(
        f"""
        ---
        id: Q-0001
        kind: inquiry
        status: active
        related: {related}
        tags:
          - motion
          - audio
        ---
        # Can this mechanism transfer?

        ## Question

        What else can use the same causal structure?

        ## Scope

        Motion systems.

        ## Desired output

        Testable concepts.

        ## Sources

        See [S-0001](sources/S-0001-source.md).

        {extra}
        """
    ).lstrip()


class ParseMarkdownTests(unittest.TestCase):
    def test_supports_inline_and_block_lists_without_yaml_dependency(self) -> None:
        parsed = parse_markdown(
            textwrap.dedent(
                """\
                ---
                id: Q-0001
                kind: inquiry
                status: active
                related: [S-0001, "K-0001"]
                tags:
                  - motion
                  - "audio synthesis"
                ---
                # Body
                """
            )
        )

        self.assertEqual(parsed.errors, ())
        self.assertEqual(parsed.metadata["related"], ["S-0001", "K-0001"])
        self.assertEqual(parsed.metadata["tags"], ["motion", "audio synthesis"])


class ValidateRepositoryTests(unittest.TestCase):
    def test_validates_records_and_skips_non_record_and_template_markdown(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            _write(root / "README.md", "# Ordinary documentation\n")
            _write(root / "docs" / "example.md", "---\nid: BAD\n---\n")
            _write(root / "templates" / "inquiry.md", "---\nid: Q-NNNN\n---\n")
            _write(root / "Q-0001" / "sources" / "S-0001-source.md", _source())
            _write(root / "Q-0001" / "README.md", _inquiry())

            report = validate(root)

            self.assertEqual(report.issues, ())
            self.assertEqual(
                {record.record_id for record in report.records}, {"Q-0001", "S-0001"}
            )

    def test_reports_duplicate_ids_invalid_vocab_and_invalid_claim_class(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            _write(root / "one.md", _source())
            _write(
                root / "two.md",
                _source(status="published").replace(
                    "[sourced]", "[speculation]"
                ),
            )

            report = validate(root)
            codes = {issue.code for issue in report.issues}

            self.assertIn("duplicate-id", codes)
            self.assertIn("invalid-status", codes)
            self.assertIn("invalid-claim-class", codes)

    def test_reports_missing_headings_references_and_local_links(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            broken_inquiry = _inquiry(
                related="[S-9999]",
                extra="[Missing notes](notes/missing.md)",
            ).replace("## Desired output", "## Deliverable")
            _write(root / "Q-0001" / "README.md", broken_inquiry)

            report = validate(root)
            codes = {issue.code for issue in report.issues}

            self.assertIn("missing-heading", codes)
            self.assertIn("missing-record-reference", codes)
            self.assertIn("broken-link", codes)

    def test_checks_id_prefix_against_record_kind(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            _write(root / "wrong.md", _source(record_id="Q-0001"))

            report = validate(root)

            self.assertIn("id-kind-mismatch", {issue.code for issue in report.issues})

    def test_ignores_code_external_links_and_markdown_link_labels(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            source = _source() + textwrap.dedent(
                """

                `[not-a-claim]`, [paper](https://example.test), [paper][citation],
                and a completed checkbox: - [x].

                [citation]: https://example.test/paper

                ```text
                [invalid-claim] K-9999 [missing](nowhere.md)
                ```
                """
            )
            _write(root / "source.md", source)

            report = validate(root)

            self.assertEqual(report.issues, ())


if __name__ == "__main__":
    unittest.main()
