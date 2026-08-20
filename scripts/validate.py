#!/usr/bin/env python3
"""Validate the Markdown records in a transfer-kernels repository.

The repository intentionally uses only a small, human-readable subset of YAML.
Keeping the parser here makes local validation possible with an unmodified Python
installation; it is not intended to be a general YAML implementation.
"""

from __future__ import annotations

import argparse
import ast
import csv
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Iterator, Mapping, Sequence
from urllib.parse import unquote, urlsplit


ALLOWED_KINDS = frozenset(
    {"inquiry", "source", "kernel", "concept", "experiment", "synthesis"}
)
ALLOWED_STATUSES = frozenset(
    {
        "draft",
        "active",
        "candidate",
        "shortlisted",
        "planned",
        "running",
        "supported",
        "rejected",
        "inconclusive",
        "archived",
    }
)
ALLOWED_CLAIM_CLASSES = frozenset(
    {"sourced", "interpretation", "transfer-hypothesis", "result"}
)

KIND_PREFIXES: Mapping[str, str] = {
    "inquiry": "Q",
    "source": "S",
    "kernel": "K",
    "concept": "I",
    "experiment": "E",
    "synthesis": "Y",
}

REQUIRED_HEADINGS: Mapping[str, tuple[str, ...]] = {
    "inquiry": ("Question", "Scope", "Desired output", "Sources"),
    "source": ("Citation", "Evidence ledger", "Limitations"),
    "kernel": (
        "Kernel statement",
        "Causal logic",
        "Invariants",
        "Boundary conditions",
        "Transfer prompts",
    ),
    "concept": (
        "Hypothesis",
        "Structural mapping",
        "Assumptions",
        "Analogy-break test",
        "Smallest experiment",
        "Scorecard",
    ),
    "experiment": (
        "Hypothesis",
        "Baseline",
        "Intervention",
        "Metrics and threshold",
        "Protocol",
        "Decision",
    ),
    "synthesis": ("Portfolio", "Rejections", "Reusable learning", "Next steps"),
}

_SKIPPED_DIRECTORIES = frozenset(
    {".git", ".github", ".venv", "__pycache__", "docs", "templates", "venv"}
)
_RECORD_ID_RE = re.compile(r"^(?P<prefix>Q|S|K|I|E|Y)-(?P<number>\d{4,})$")
_RECORD_REFERENCE_RE = re.compile(r"(?<![A-Z0-9])(?:Q|S|K|I|E|Y)-\d{4,}(?![A-Z0-9])")
_HEADING_RE = re.compile(r"^#{1,6}\s+(.+?)\s*#*\s*$")
_CLAIM_LABEL_RE = re.compile(
    r"(?<![!\\])\[(?P<label>[a-z][a-z-]*)\](?!\s*[\[(])"
)
_INLINE_LINK_RE = re.compile(
    r"!?\[[^\]\n]*\]\((?P<destination><[^>\n]+>|[^)\n]+)\)"
)
_REFERENCE_LINK_RE = re.compile(
    r"^\s{0,3}\[[^\]\n]+\]:\s*(?P<destination><[^>\n]+>|\S+)", re.MULTILINE
)
_REFERENCE_STYLE_LINK_RE = re.compile(r"!?\[[^\]\n]*\]\[[^\]\n]*\]")
_FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")
_FRONT_MATTER_KEY_RE = re.compile(r"^(?P<key>[A-Za-z_][A-Za-z0-9_-]*):(?P<value>.*)$")


@dataclass(frozen=True)
class ValidationIssue:
    """One actionable validation failure."""

    path: Path
    code: str
    message: str
    line: int | None = None

    def __str__(self) -> str:
        location = str(self.path)
        if self.line is not None:
            location = f"{location}:{self.line}"
        return f"{location}: {self.message} [{self.code}]"


@dataclass(frozen=True)
class Record:
    """A Markdown record and its parsed front matter."""

    path: Path
    metadata: Mapping[str, object]
    body: str
    body_start_line: int

    @property
    def record_id(self) -> str | None:
        value = self.metadata.get("id")
        return value if isinstance(value, str) and value else None

    @property
    def kind(self) -> str | None:
        value = self.metadata.get("kind")
        return value.casefold() if isinstance(value, str) and value else None


@dataclass(frozen=True)
class ValidationReport:
    """Records discovered and issues produced during one validation run."""

    records: tuple[Record, ...]
    issues: tuple[ValidationIssue, ...]


@dataclass(frozen=True)
class _ParsedMarkdown:
    metadata: Mapping[str, object] | None
    body: str
    body_start_line: int
    errors: tuple[tuple[int, str], ...]


def _strip_yaml_comment(value: str) -> str:
    quote: str | None = None
    escaped = False
    for index, character in enumerate(value):
        if escaped:
            escaped = False
            continue
        if character == "\\" and quote == '"':
            escaped = True
            continue
        if character in {"'", '"'}:
            if quote is None:
                quote = character
            elif quote == character:
                quote = None
            continue
        if character == "#" and quote is None and (
            index == 0 or value[index - 1].isspace()
        ):
            return value[:index].rstrip()
    return value.rstrip()


def _parse_scalar(raw_value: str) -> object:
    value = _strip_yaml_comment(raw_value).strip()
    if not value:
        return ""
    if value[0] in {"'", '"'}:
        try:
            parsed = ast.literal_eval(value)
        except (SyntaxError, ValueError) as error:
            raise ValueError("invalid quoted value") from error
        if not isinstance(parsed, str):
            raise ValueError("quoted front-matter values must be strings")
        return parsed
    lowered = value.casefold()
    if lowered in {"true", "false"}:
        return lowered == "true"
    if lowered in {"null", "none", "~"}:
        return None
    if re.fullmatch(r"-?\d+", value):
        return int(value)
    return value


def _parse_inline_list(raw_value: str) -> list[object]:
    value = _strip_yaml_comment(raw_value).strip()
    if not (value.startswith("[") and value.endswith("]")):
        raise ValueError("inline lists must end with ']'")
    inner = value[1:-1].strip()
    if not inner:
        return []
    try:
        fields = next(csv.reader([inner], skipinitialspace=True))
    except csv.Error as error:
        raise ValueError("invalid inline list") from error
    return [_parse_scalar(field) for field in fields]


def _parse_front_matter(
    lines: Sequence[str], start_line: int = 2
) -> tuple[dict[str, object], list[tuple[int, str]]]:
    metadata: dict[str, object] = {}
    errors: list[tuple[int, str]] = []
    pending_list_key: str | None = None

    for offset, line in enumerate(lines):
        line_number = start_line + offset
        if not line.strip() or line.lstrip().startswith("#"):
            continue

        list_item = re.match(r"^\s+-\s+(.*)$", line)
        if list_item:
            if pending_list_key is None:
                errors.append((line_number, "list item has no preceding key"))
                continue
            cast_list = metadata[pending_list_key]
            assert isinstance(cast_list, list)
            try:
                cast_list.append(_parse_scalar(list_item.group(1)))
            except ValueError as error:
                errors.append((line_number, str(error)))
            continue

        if line[0].isspace():
            errors.append((line_number, "nested YAML mappings are not supported"))
            continue

        match = _FRONT_MATTER_KEY_RE.match(line)
        if not match:
            errors.append((line_number, "expected a 'key: value' front-matter entry"))
            pending_list_key = None
            continue

        key = match.group("key").casefold()
        raw_value = match.group("value").strip()
        if key in metadata:
            errors.append((line_number, f"duplicate front-matter key '{key}'"))
            pending_list_key = None
            continue

        try:
            if not raw_value:
                metadata[key] = []
                pending_list_key = key
            elif raw_value.startswith("["):
                metadata[key] = _parse_inline_list(raw_value)
                pending_list_key = None
            else:
                metadata[key] = _parse_scalar(raw_value)
                pending_list_key = None
        except ValueError as error:
            errors.append((line_number, str(error)))
            pending_list_key = None

    return metadata, errors


def parse_markdown(text: str) -> _ParsedMarkdown:
    """Parse optional front matter from Markdown text.

    A file without a leading ``---`` is ordinary documentation and is not a
    record. A malformed front-matter block is returned with an error so it
    cannot silently escape validation.
    """

    text = text.removeprefix("\ufeff")
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return _ParsedMarkdown(None, text, 1, ())

    closing_index = next(
        (index for index, line in enumerate(lines[1:], start=1) if line.strip() == "---"),
        None,
    )
    if closing_index is None:
        return _ParsedMarkdown(None, "", 1, ((1, "front matter is missing its closing '---'"),))

    metadata, errors = _parse_front_matter(lines[1:closing_index])
    body = "\n".join(lines[closing_index + 1 :])
    if text.endswith(("\n", "\r")):
        body += "\n"
    return _ParsedMarkdown(metadata, body, closing_index + 2, tuple(errors))


def _iter_markdown_paths(root: Path) -> Iterator[Path]:
    for path in sorted(root.rglob("*.md")):
        relative_parts = path.relative_to(root).parts[:-1]
        if any(part.casefold() in _SKIPPED_DIRECTORIES for part in relative_parts):
            continue
        if path.is_file():
            yield path


def _without_code(markdown: str) -> str:
    output: list[str] = []
    fence_marker: str | None = None
    for line in markdown.splitlines(keepends=True):
        fence = _FENCE_RE.match(line)
        if fence:
            marker = fence.group(1)[0]
            if fence_marker is None:
                fence_marker = marker
            elif fence_marker == marker:
                fence_marker = None
            output.append("\n" if line.endswith(("\n", "\r")) else "")
            continue
        if fence_marker is not None:
            output.append("\n" if line.endswith(("\n", "\r")) else "")
            continue
        output.append(re.sub(r"`[^`\n]*`", "", line))
    return "".join(output)


def _normalize_heading(heading: str) -> str:
    heading = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", heading)
    heading = re.sub(r"\s+\{#[^}]+\}\s*$", "", heading)
    heading = re.sub(r"[`*_~]", "", heading)
    return re.sub(r"[^a-z0-9]+", " ", heading.casefold()).strip()


def _headings(markdown: str) -> set[str]:
    headings: set[str] = set()
    for line in _without_code(markdown).splitlines():
        match = _HEADING_RE.match(line)
        if match:
            headings.add(_normalize_heading(match.group(1)))
    return headings


def _walk_strings(value: object) -> Iterable[str]:
    if isinstance(value, str):
        yield value
    elif isinstance(value, Mapping):
        for nested in value.values():
            yield from _walk_strings(nested)
    elif isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray)):
        for nested in value:
            yield from _walk_strings(nested)


def _record_references(record: Record) -> set[str]:
    references: set[str] = set()
    for key, value in record.metadata.items():
        if key == "id":
            continue
        for text in _walk_strings(value):
            references.update(_RECORD_REFERENCE_RE.findall(text))
    references.update(_RECORD_REFERENCE_RE.findall(_without_code(record.body)))
    return references


def _line_number(text: str, position: int, initial_line: int) -> int:
    return initial_line + text.count("\n", 0, position)


def _link_destination(raw_destination: str) -> str:
    destination = raw_destination.strip()
    if destination.startswith("<") and ">" in destination:
        return destination[1 : destination.index(">")]
    return destination.split(maxsplit=1)[0] if destination else ""


def _validate_local_link(
    destination: str, record: Record, root: Path, line: int
) -> ValidationIssue | None:
    destination = _link_destination(destination)
    if not destination or destination.startswith(("#", "//")):
        return None

    parsed = urlsplit(destination)
    if parsed.scheme:
        return None
    link_path = unquote(parsed.path)
    if not link_path:
        return None

    if link_path.startswith(("/", "\\")):
        candidate = root / link_path.lstrip("/\\")
    else:
        candidate = record.path.parent / link_path
    resolved_root = root.resolve()
    resolved_candidate = candidate.resolve()
    try:
        resolved_candidate.relative_to(resolved_root)
    except ValueError:
        return ValidationIssue(
            record.path,
            "link-outside-repository",
            f"local link escapes the repository: {destination}",
            line,
        )
    if not resolved_candidate.exists():
        return ValidationIssue(
            record.path,
            "broken-link",
            f"local link target does not exist: {destination}",
            line,
        )
    return None


def _link_issues(record: Record, root: Path) -> Iterator[ValidationIssue]:
    markdown = _without_code(record.body)
    seen: set[tuple[int, str]] = set()
    for pattern in (_INLINE_LINK_RE, _REFERENCE_LINK_RE):
        for match in pattern.finditer(markdown):
            destination = match.group("destination")
            line = _line_number(markdown, match.start(), record.body_start_line)
            key = (line, destination)
            if key in seen:
                continue
            seen.add(key)
            issue = _validate_local_link(destination, record, root, line)
            if issue is not None:
                yield issue


def _record_issues(record: Record) -> Iterator[ValidationIssue]:
    metadata = record.metadata
    for required_key in ("id", "kind", "status"):
        value = metadata.get(required_key)
        if not isinstance(value, str) or not value.strip():
            yield ValidationIssue(
                record.path,
                "missing-front-matter-field",
                f"front matter requires a non-empty string '{required_key}'",
                1,
            )

    record_id = record.record_id
    kind = record.kind
    status_value = metadata.get("status")
    status = status_value.casefold() if isinstance(status_value, str) else None

    id_match = _RECORD_ID_RE.fullmatch(record_id) if record_id else None
    if record_id and id_match is None:
        yield ValidationIssue(
            record.path,
            "invalid-id",
            "id must use Q-, S-, K-, I-, E-, or Y- followed by at least four digits",
            2,
        )
    if kind is not None and kind not in ALLOWED_KINDS:
        yield ValidationIssue(
            record.path,
            "invalid-kind",
            f"unknown kind '{kind}'; expected one of: {', '.join(sorted(ALLOWED_KINDS))}",
            1,
        )
    elif kind is not None and id_match is not None:
        expected_prefix = KIND_PREFIXES[kind]
        if id_match.group("prefix") != expected_prefix:
            yield ValidationIssue(
                record.path,
                "id-kind-mismatch",
                f"kind '{kind}' requires an {expected_prefix}- id",
                2,
            )
    if status is not None and status not in ALLOWED_STATUSES:
        yield ValidationIssue(
            record.path,
            "invalid-status",
            f"unknown status '{status}'; expected one of: {', '.join(sorted(ALLOWED_STATUSES))}",
            1,
        )

    if kind in REQUIRED_HEADINGS:
        present_headings = _headings(record.body)
        for required_heading in REQUIRED_HEADINGS[kind]:
            if _normalize_heading(required_heading) not in present_headings:
                yield ValidationIssue(
                    record.path,
                    "missing-heading",
                    f"{kind} record is missing heading '{required_heading}'",
                )

    prose = _without_code(record.body)
    prose = _INLINE_LINK_RE.sub("", prose)
    prose = _REFERENCE_STYLE_LINK_RE.sub("", prose)
    prose = _REFERENCE_LINK_RE.sub("", prose)
    for match in _CLAIM_LABEL_RE.finditer(prose):
        label = match.group("label")
        if label != "x" and label not in ALLOWED_CLAIM_CLASSES:
            yield ValidationIssue(
                record.path,
                "invalid-claim-class",
                f"unknown claim class '[{label}]'; expected one of: "
                + ", ".join(f"[{item}]" for item in sorted(ALLOWED_CLAIM_CLASSES)),
                _line_number(prose, match.start(), record.body_start_line),
            )


def validate(root: Path | str) -> ValidationReport:
    """Validate a repository root and return all records and issues."""

    root = Path(root).resolve()
    records: list[Record] = []
    issues: list[ValidationIssue] = []

    if not root.is_dir():
        return ValidationReport(
            (),
            (
                ValidationIssue(
                    root, "invalid-root", "repository root is not a directory"
                ),
            ),
        )

    for path in _iter_markdown_paths(root):
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as error:
            issues.append(
                ValidationIssue(path, "unreadable-file", f"cannot read UTF-8 Markdown: {error}")
            )
            continue
        parsed = parse_markdown(text)
        for line, message in parsed.errors:
            issues.append(ValidationIssue(path, "invalid-front-matter", message, line))
        if parsed.metadata is None:
            continue
        record = Record(path, parsed.metadata, parsed.body, parsed.body_start_line)
        records.append(record)
        issues.extend(_record_issues(record))

    first_by_id: dict[str, Path] = {}
    for record in records:
        if record.record_id is None:
            continue
        identity = record.record_id.casefold()
        first_path = first_by_id.get(identity)
        if first_path is None:
            first_by_id[identity] = record.path
        else:
            issues.append(
                ValidationIssue(
                    record.path,
                    "duplicate-id",
                    f"duplicate id '{record.record_id}'; first declared in "
                    f"{first_path.relative_to(root)}",
                    2,
                )
            )

    known_ids = {record.record_id for record in records if record.record_id is not None}
    for record in records:
        for reference in sorted(_record_references(record)):
            if reference not in known_ids:
                issues.append(
                    ValidationIssue(
                        record.path,
                        "missing-record-reference",
                        f"record reference '{reference}' does not resolve",
                    )
                )
        issues.extend(_link_issues(record, root))

    issues.sort(key=lambda issue: (str(issue.path).casefold(), issue.line or 0, issue.code))
    return ValidationReport(tuple(records), tuple(issues))


def validate_repository(root: Path | str) -> list[ValidationIssue]:
    """Compatibility-friendly shorthand returning only validation issues."""

    return list(validate(root).issues)


def _display_path(path: Path, root: Path) -> str:
    try:
        return str(path.relative_to(root))
    except ValueError:
        return str(path)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "root",
        nargs="?",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="repository root (defaults to the parent of scripts/)",
    )
    args = parser.parse_args(argv)
    root = args.root.resolve()
    report = validate(root)

    if report.issues:
        for issue in report.issues:
            location = _display_path(issue.path, root)
            if issue.line is not None:
                location += f":{issue.line}"
            print(f"{location}: {issue.message} [{issue.code}]", file=sys.stderr)
        print(
            f"Validation failed with {len(report.issues)} issue(s) "
            f"across {len(report.records)} record(s).",
            file=sys.stderr,
        )
        return 1

    print(f"Validation passed: {len(report.records)} record(s) checked.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
