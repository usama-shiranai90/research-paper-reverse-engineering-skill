#!/usr/bin/env python3
"""Validate the Awesome Reproducibility plugin structure.

Checks both Codex and Claude compatibility manifests plus skill structure:
- .codex-plugin/plugin.json and .claude-plugin/plugin.json exist and are valid JSON
- every skills/*/ has a SKILL.md with `name` + `description` frontmatter
- every agents/*.md has `name` + `description` frontmatter
- referenced files in skill bodies (references/*.md) exist

Exit non-zero on any failure so CI fails loudly.
"""
from __future__ import annotations
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KEBAB = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
errors: list[str] = []
checks = 0


def check(cond: bool, ok: str, bad: str) -> None:
    global checks
    checks += 1
    if cond:
        print(f"  ok   {ok}")
    else:
        errors.append(bad)
        print(f"  FAIL {bad}")


def frontmatter(md: Path) -> dict:
    text = md.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end == -1:
        return {}
    block = text[3:end]
    fields: dict[str, str] = {}
    for line in block.splitlines():
        m = re.match(r"^([A-Za-z_]+):\s*(.*)$", line)
        if m:
            fields[m.group(1)] = m.group(2)
    return fields


print("== manifests ==")
for platform in (".codex-plugin", ".claude-plugin"):
    manifest = ROOT / platform / "plugin.json"
    check(manifest.exists(), f"{platform}/plugin.json present",
          f"missing {platform}/plugin.json")
    if manifest.exists():
        try:
            data = json.loads(manifest.read_text(encoding="utf-8"))
            name = data.get("name", "")
            check(bool(KEBAB.match(name)), f"{platform}: name '{name}' is kebab-case",
                  f"{platform}: plugin name '{name}' is not kebab-case")
        except json.JSONDecodeError as e:
            errors.append(f"{platform}/plugin.json invalid JSON: {e}")
            print(f"  FAIL {platform}/plugin.json invalid JSON: {e}")

for required in ("LOOP.md", "STATE.md", "loop-budget.md", "loop-run-log.jsonl"):
    check((ROOT / required).exists(), f"{required} present", f"missing {required}")

print("== skills ==")
skills = sorted((ROOT / "skills").glob("*/"))
check(len(skills) > 0, f"{len(skills)} skill dirs found", "no skills/ directories")
for d in skills:
    sk = d / "SKILL.md"
    if not sk.exists():
        check(False, "", f"{d.name}: no SKILL.md")
        continue
    fm = frontmatter(sk)
    check("name" in fm and "description" in fm,
          f"{d.name}: frontmatter ok",
          f"{d.name}: SKILL.md missing name/description frontmatter")
    # references pointed at in the body should exist
    body = sk.read_text(encoding="utf-8")
    for ref in re.findall(r"references/[\w./-]+\.md", body):
        rp = d / ref
        if "references/" in ref:
            check(rp.exists(), f"{d.name}: {ref} exists",
                  f"{d.name}: references '{ref}' not found on disk")

print("== agents ==")
agents = sorted((ROOT / "agents").glob("*.md"))
for a in agents:
    fm = frontmatter(a)
    check("name" in fm and "description" in fm,
          f"{a.name}: frontmatter ok",
          f"{a.name}: missing name/description frontmatter")

print()
if errors:
    print(f"FAILED: {len(errors)} error(s) across {checks} checks")
    for e in errors:
        print(f"  - {e}")
    sys.exit(1)
print(f"PASSED: {checks} checks, 0 errors")
