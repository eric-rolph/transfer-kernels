from __future__ import annotations

import tempfile
import textwrap
import unittest
from datetime import date
from pathlib import Path

from scripts.new_inquiry import ScaffoldError, scaffold_inquiry, slugify


class NewInquiryTests(unittest.TestCase):
    def _root_with_template(self, temporary_directory: str) -> Path:
        root = Path(temporary_directory)
        template = root / "templates" / "inquiry.md"
        template.parent.mkdir(parents=True)
        template.write_text(
            textwrap.dedent(
                """\
                ---
                id: Q-<NNNN>
                kind: inquiry
                status: {{status}}
                created: {{date}}
                related: []
                tags: []
                ---
                # <Question title>

                ## Question

                <Write one exact question.>

                ## Scope

                <!-- Define the boundary. -->

                ## Desired output

                <!-- Describe the decision or artifact. -->

                ## Sources

                <!-- Add source record links. -->
                """
            ),
            encoding="utf-8",
        )
        return root

    def test_scaffolds_next_id_slug_and_template_values(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = self._root_with_template(temporary_directory)
            existing = root / "inquiries" / "Q-0002-existing" / "README.md"
            existing.parent.mkdir(parents=True)
            existing.write_text("---\nid: Q-0002\n---\n", encoding="utf-8")

            result = scaffold_inquiry(
                root,
                "Could precision and expression be separated?",
                today=date(2026, 8, 20),
            )

            self.assertEqual(result.inquiry_id, "Q-0003")
            self.assertEqual(
                result.destination.name,
                "Q-0003-could-precision-and-expression-be-separated",
            )
            readme = result.destination / "README.md"
            contents = readme.read_text(encoding="utf-8")
            self.assertIn("id: Q-0003", contents)
            self.assertIn("created: 2026-08-20", contents)
            self.assertIn("status: draft", contents)
            self.assertNotIn("{{", contents)

    def test_refuses_to_overwrite_an_existing_inquiry(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = self._root_with_template(temporary_directory)
            destination = root / "inquiries" / "Q-0001-repeat"
            destination.mkdir(parents=True)

            with self.assertRaisesRegex(ScaffoldError, "already exists"):
                scaffold_inquiry(root, "Repeat", inquiry_id="Q-0001")

    def test_refuses_a_duplicate_id_even_when_the_slug_differs(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = self._root_with_template(temporary_directory)
            existing = root / "inquiries" / "Q-0007-original" / "README.md"
            existing.parent.mkdir(parents=True)
            existing.write_text("---\nid: Q-0007\n---\n", encoding="utf-8")

            with self.assertRaisesRegex(ScaffoldError, "id already exists"):
                scaffold_inquiry(root, "Different title", inquiry_id="Q-0007")

    def test_can_render_a_template_directory(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            template = root / "templates" / "inquiry"
            template.mkdir(parents=True)
            (template / "README.md").write_text("# {{question}}\n", encoding="utf-8")
            (template / "notes-{{id}}.md").write_text("{{slug}}\n", encoding="utf-8")

            result = scaffold_inquiry(root, "A useful question?")

            self.assertTrue((result.destination / "README.md").is_file())
            self.assertEqual(
                (result.destination / "notes-Q-0001.md").read_text(encoding="utf-8"),
                "a-useful-question\n",
            )

    def test_slugify_requires_portable_content(self) -> None:
        self.assertEqual(slugify("Café + Motion!"), "cafe-motion")
        with self.assertRaises(ScaffoldError):
            slugify("— ? —")


if __name__ == "__main__":
    unittest.main()
