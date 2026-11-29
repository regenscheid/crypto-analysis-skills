#!/usr/bin/env python3
"""Audit installed Agent Skills and emit a deterministic inventory."""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import unquote as unquote_url


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
DESCRIPTION_MAX = 300
NAME_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
FIELD_PATTERN = re.compile(r"^(name|description):\s*(.+?)\s*$")
MARKDOWN_LINK_PATTERN = re.compile(r"\[[^]]*]\(([^)]+)\)")
FENCED_CODE = re.compile(r"^ {0,3}(`{3,}|~{3,})[^\n]*\n.*?^ {0,3}\1[ \t]*$", re.MULTILINE | re.DOTALL)


def unquote(value: str) -> str:
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        if value[0] == '"':
            return json.loads(value)
        return value[1:-1].replace("''", "'")
    return value


def parse_frontmatter(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("missing opening frontmatter delimiter")
    try:
        end = next(index for index in range(1, len(lines)) if lines[index].strip() == "---")
    except StopIteration as error:
        raise ValueError("missing closing frontmatter delimiter") from error
    fields: dict[str, str] = {}
    for line in lines[1:end]:
        match = FIELD_PATTERN.match(line)
        if match:
            fields[match.group(1)] = unquote(match.group(2))
    return fields


def relative_links(path: Path, *, with_fragments: bool = False) -> list[str]:
    links = []
    prose = FENCED_CODE.sub("", path.read_text(encoding="utf-8"))
    for target in MARKDOWN_LINK_PATTERN.findall(prose):
        target = target.strip()
        if target.startswith(("/", "http://", "https://", "mailto:")):
            continue
        if " " in target and not target.startswith("<"):
            continue
        target = target.strip("<>")
        if not with_fragments:
            target = target.partition("#")[0]
        if target:
            links.append(target)
    return links


def heading_anchors(path: Path) -> set[str]:
    prose = FENCED_CODE.sub("", path.read_text(encoding="utf-8"))
    anchors = set()
    for title in re.findall(r"^ {0,3}#{1,6}[ \t]+(.+)$", prose, re.MULTILINE):
        title = re.sub(r"[ \t]+#+[ \t]*$", "", title)
        slug = re.sub(r"[^\w -]", "", title.strip().lower()).replace(" ", "-")
        anchor = slug
        index = 0
        while anchor in anchors:
            index += 1
            anchor = f"{slug}-{index}"
        anchors.add(anchor)
    return anchors


def missing_relative_links(path: Path) -> list[str]:
    missing = []
    for target in relative_links(path, with_fragments=True):
        link, _, fragment = target.partition("#")
        destination = path.parent / unquote_url(link) if link else path
        if not destination.exists() or (
            fragment and destination.suffix == ".md" and unquote_url(fragment) not in heading_anchors(destination)
        ):
            missing.append(target)
    return missing


def audit(skills_root: Path) -> tuple[dict[str, object], list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    records: list[dict[str, object]] = []

    for path in sorted(skills_root.glob("*/SKILL.md")):
        directory = path.parent.name
        line_count = len(path.read_text(encoding="utf-8").splitlines())
        try:
            frontmatter = parse_frontmatter(path)
        except ValueError as error:
            errors.append(f"{directory}: {error}")
            continue

        name = frontmatter.get("name", "")
        description = frontmatter.get("description", "")
        if not name:
            errors.append(f"{directory}: missing name")
        elif not NAME_PATTERN.fullmatch(name):
            errors.append(f"{directory}: invalid name {name!r}")
        elif len(name) > 64:
            errors.append(f"{directory}: name exceeds 64 characters")
        if name != directory:
            errors.append(f"{directory}: frontmatter name is {name!r}")
        if not description:
            errors.append(f"{directory}: missing description")
        elif len(description) > DESCRIPTION_MAX:
            errors.append(f"{directory}: description is {len(description)} characters, over {DESCRIPTION_MAX}")
        elif len(description.split()) < 8:
            warnings.append(f"{directory}: description may under-trigger ({len(description.split())} words)")
        elif len(description.split()) > 100:
            warnings.append(f"{directory}: description is long ({len(description.split())} words)")
        if line_count > 500:
            warnings.append(f"{directory}: SKILL.md is {line_count} lines; prefer progressive disclosure")

        missing_links = []
        for markdown in sorted(path.parent.rglob("*.md")):
            for link in missing_relative_links(markdown):
                rendered = f"{markdown.relative_to(path.parent)} -> {link}"
                missing_links.append(rendered)
                errors.append(f"{directory}: broken link {rendered}")

        records.append(
            {
                "name": name,
                "description": description,
                "description_words": len(description.split()),
                "lines": line_count,
                "missing_relative_links": missing_links,
            }
        )

    counts = Counter(record["name"] for record in records)
    for name, count in sorted(counts.items()):
        if count > 1:
            errors.append(f"duplicate skill name {name!r}: {count} copies")

    report: dict[str, object] = {
        "schema_version": 1,
        "skill_count": len(records),
        "description_words": sum(int(record["description_words"]) for record in records),
        "skill_body_lines": sum(int(record["lines"]) for record in records),
        "warnings": len(warnings),
        "errors": len(errors),
        "skills": records,
    }
    return report, errors, warnings


def validate_routing_cases(path: Path, skill_names: set[str]) -> list[str]:
    failures: list[str] = []
    cases = json.loads(path.read_text(encoding="utf-8"))
    for case in cases["cases"]:
        for name in case["expected_skills"]:
            if name not in skill_names:
                failures.append(f"routing case {case['id']}: unknown skill {name}")
    return failures


def validate_adapter_contract(path: Path) -> list[str]:
    failures: list[str] = []
    contract = json.loads(path.read_text(encoding="utf-8"))
    adapter = REPOSITORY_ROOT / contract["adapter"]
    if not adapter.is_file():
        return [f"adapter contract: missing adapter {contract['adapter']}"]

    text = adapter.read_text(encoding="utf-8")
    for literal in contract.get("required_literals", []):
        if literal not in text:
            failures.append(f"adapter contract: missing required literal {literal!r}")
    for literal in contract.get("forbidden_literals", []):
        if literal in text:
            failures.append(f"adapter contract: forbidden literal remains {literal!r}")
    return failures


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--skills-root", type=Path, default=REPOSITORY_ROOT / "skills")
    parser.add_argument("--output", type=Path, default=REPOSITORY_ROOT / "reports" / "skill-inventory.json")
    parser.add_argument("--registry-output", type=Path, default=REPOSITORY_ROOT / "config" / "skill-registry.json")
    parser.add_argument("--routing-cases", type=Path, default=REPOSITORY_ROOT / "tests" / "routing-cases.json")
    parser.add_argument(
        "--adapter-contract",
        type=Path,
        default=REPOSITORY_ROOT / "tests" / "claude-science-adapter-contract.json",
    )
    parser.add_argument("--import-manifest", type=Path, default=REPOSITORY_ROOT / "config" / "imported-skills.json")
    args = parser.parse_args()

    report, errors, warnings = audit(args.skills_root)
    imported = json.loads(args.import_manifest.read_text(encoding="utf-8"))
    domains = {
        record["installed_name"]: record["domain"]
        for record in imported["skills"]
    }
    for record in report["skills"]:
        record["domain"] = domains.get(str(record["name"]), "core")
    report["skills_by_domain"] = dict(
        sorted(Counter(str(record["domain"]) for record in report["skills"]).items())
    )
    skill_names = {str(record["name"]) for record in report["skills"]}
    errors.extend(validate_routing_cases(args.routing_cases, skill_names))
    errors.extend(validate_adapter_contract(args.adapter_contract))
    root = args.skills_root.parent
    for markdown in [root / "README.md", *sorted((root / "tests").glob("*.md"))]:
        if markdown.is_file():
            for link in missing_relative_links(markdown):
                errors.append(f"{markdown.relative_to(root)}: broken link {link}")
    report["errors"] = len(errors)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    registry = {
        "schema_version": 1,
        "id_contract": "skill_id is exactly the Agent Skill name from SKILL.md frontmatter",
        "skill_count": len(report["skills"]),
        "skills": [
            {
                "skill_id": record["name"],
                "domain": record["domain"],
            }
            for record in report["skills"]
        ],
    }
    args.registry_output.parent.mkdir(parents=True, exist_ok=True)
    args.registry_output.write_text(
        json.dumps(registry, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )

    for warning in warnings:
        print(f"WARNING: {warning}", file=sys.stderr)
    for error in errors:
        print(f"ERROR: {error}", file=sys.stderr)
    print(
        f"audited {report['skill_count']} skills: "
        f"{len(errors)} errors, {len(warnings)} warnings"
    )
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
