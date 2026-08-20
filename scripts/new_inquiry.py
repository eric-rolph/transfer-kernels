#!/usr/bin/env python3
"""Create the next inquiry directory from the repository's inquiry template."""

from __future__ import annotations

import argparse
import re
import sys
import unicodedata
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Mapping, Sequence


_INQUIRY_ID_RE = re.compile(r"^Q-(?P<number>\d{4,})$")
_INQUIRY_DECLARATION_RE = re.compile(
    r"^id:\s*(?P<id>Q-\d{4,})\s*(?:#.*)?$", re.MULTILINE
)
_TOKEN_RE = re.compile(
    r"\{\{\s*(?P<name>id|title|question|slug|date|status)\s*\}\}",
    re.IGNORECASE,
)
_SCAN_SKIPPED_DIRECTORIES = frozenset(
    {".git", ".github", "__pycache__", "docs", "scripts", "templates", "tests"}
)


class ScaffoldError(RuntimeError):
    """Raised when an inquiry cannot be scaffolded safely."""


@dataclass(frozen=True)
class ScaffoldResult:
    inquiry_id: str
    destination: Path
    files: tuple[Path, ...]


def slugify(value: str) -> str:
    """Return a portable, lowercase filename slug."""

    ascii_value = (
        unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii")
    )
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_value.casefold()).strip("-")
    if not slug:
        raise ScaffoldError("question must contain at least one letter or number")
    return slug[:80].rstrip("-")


def existing_inquiry_ids(root: Path) -> set[str]:
    """Read inquiry IDs only from leading front-matter blocks in record files."""

    inquiry_ids: set[str] = set()
    for path in root.rglob("*.md"):
        relative_parts = path.relative_to(root).parts[:-1]
        if any(
            part.casefold() in _SCAN_SKIPPED_DIRECTORIES for part in relative_parts
        ):
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            continue
        lines = text.removeprefix("\ufeff").splitlines()
        if not lines or lines[0].strip() != "---":
            continue
        closing_index = next(
            (
                index
                for index, line in enumerate(lines[1:], start=1)
                if line.strip() == "---"
            ),
            None,
        )
        if closing_index is None:
            continue
        front_matter = "\n".join(lines[1:closing_index])
        inquiry_ids.update(
            match.group("id")
            for match in _INQUIRY_DECLARATION_RE.finditer(front_matter)
        )
    return inquiry_ids


def next_inquiry_id(root: Path) -> str:
    """Allocate the next repository-wide Q-number without modifying the tree."""

    numbers = [
        int(inquiry_id.split("-", 1)[1])
        for inquiry_id in existing_inquiry_ids(root)
    ]
    number = max(numbers, default=0) + 1
    return f"Q-{number:04d}"


def render_template(template: str, values: Mapping[str, str]) -> str:
    """Render supported tokens, including the repository's angle placeholders."""

    def replace_token(match: re.Match[str]) -> str:
        return values[match.group("name").casefold()]

    rendered = _TOKEN_RE.sub(replace_token, template)
    for marker in ("Q-<NNNN>", "Q-NNNN", "Q-XXXX", "Q-0000"):
        rendered = rendered.replace(marker, values["id"])
    rendered = rendered.replace("<Question title>", values["title"])
    rendered = rendered.replace("<Write one exact question.>", values["question"])
    return rendered


def _resolve_template(root: Path, template: Path | None) -> Path:
    if template is not None:
        resolved = template if template.is_absolute() else root / template
    else:
        directory_template = root / "templates" / "inquiry"
        file_template = root / "templates" / "inquiry.md"
        resolved = directory_template if directory_template.is_dir() else file_template
    if not resolved.exists():
        raise ScaffoldError(f"inquiry template does not exist: {resolved}")
    return resolved.resolve()


def _render_template_tree(
    template: Path, destination: Path, values: Mapping[str, str]
) -> list[tuple[Path, bytes]]:
    rendered_files: list[tuple[Path, bytes]] = []
    if template.is_file():
        try:
            contents = template.read_text(encoding="utf-8")
        except UnicodeError as error:
            raise ScaffoldError(f"template is not UTF-8 text: {template}") from error
        rendered_files.append(
            (destination / "README.md", render_template(contents, values).encode("utf-8"))
        )
        return rendered_files

    for source in sorted(path for path in template.rglob("*") if path.is_file()):
        relative = source.relative_to(template)
        rendered_parts = [render_template(part, values) for part in relative.parts]
        target = destination.joinpath(*rendered_parts)
        try:
            contents = source.read_text(encoding="utf-8")
        except UnicodeError:
            data = source.read_bytes()
        else:
            data = render_template(contents, values).encode("utf-8")
        rendered_files.append((target, data))
    if not rendered_files:
        raise ScaffoldError(f"inquiry template directory is empty: {template}")
    return rendered_files


def scaffold_inquiry(
    root: Path | str,
    question: str,
    *,
    inquiry_id: str | None = None,
    slug: str | None = None,
    template: Path | None = None,
    output: Path | None = None,
    today: date | None = None,
) -> ScaffoldResult:
    """Scaffold one inquiry and refuse to overwrite an existing destination."""

    root = Path(root).resolve()
    if not root.is_dir():
        raise ScaffoldError(f"repository root is not a directory: {root}")
    question = question.strip()
    if not question:
        raise ScaffoldError("question cannot be empty")

    inquiry_id = inquiry_id or next_inquiry_id(root)
    if _INQUIRY_ID_RE.fullmatch(inquiry_id) is None:
        raise ScaffoldError("inquiry id must use Q- followed by at least four digits")
    if inquiry_id in existing_inquiry_ids(root):
        raise ScaffoldError(f"inquiry id already exists: {inquiry_id}")
    inquiry_slug = slugify(slug) if slug is not None else slugify(question)
    template_path = _resolve_template(root, template)
    destination = (
        output if output is not None and output.is_absolute() else root / (output or "inquiries")
    )
    if output is None:
        destination = destination / f"{inquiry_id}-{inquiry_slug}"
    destination = destination.resolve()
    try:
        destination.relative_to(root)
    except ValueError as error:
        raise ScaffoldError("output must stay inside the repository") from error
    if destination.exists():
        raise ScaffoldError(f"destination already exists: {destination}")

    values = {
        "id": inquiry_id,
        "title": question,
        "question": question,
        "slug": inquiry_slug,
        "date": (today or date.today()).isoformat(),
        "status": "draft",
    }
    rendered_files = _render_template_tree(template_path, destination, values)

    destination.mkdir(parents=True, exist_ok=False)
    created: list[Path] = []
    for target, data in rendered_files:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        created.append(target)
    return ScaffoldResult(inquiry_id, destination, tuple(created))


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("question", help="the seed question to record")
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="repository root (defaults to the parent of scripts/)",
    )
    parser.add_argument("--id", dest="inquiry_id", help="explicit Q- id")
    parser.add_argument("--slug", help="override the question-derived slug")
    parser.add_argument("--template", type=Path, help="template file or directory")
    parser.add_argument(
        "--output",
        type=Path,
        help="explicit destination directory inside the repository",
    )
    args = parser.parse_args(argv)
    try:
        result = scaffold_inquiry(
            args.root,
            args.question,
            inquiry_id=args.inquiry_id,
            slug=args.slug,
            template=args.template,
            output=args.output,
        )
    except ScaffoldError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    print(f"Created {result.inquiry_id} at {result.destination}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
