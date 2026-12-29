#!/usr/bin/env python3
"""Validate the Skill metadata and the example assets in this repository.

This is intentionally dependency-free so the GitHub Actions workflow can run
with only Python's standard library.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

EXPECTED_NAME = "sw-rough-modeling"
EXPECTED_DESCRIPTION = (
    "当用户用自然语言描述一个大致机械零件、支架、板件、法兰、壳体或简单装配，"
    "并要求‘帮我建一个/画一个/做个大概这样的东西’时使用。即使用户没有给完整尺寸，"
    "也先按工程常识补全默认参数并建模；不适用于精确参数化改型、复杂公差链设计或仅出工程图的任务。"
)

REQUIRED_HEADINGS = [
    "## 1. 需求解析",
    "## 2. 前置检查",
    "## 3. 建模工作流",
    "## 4. 验收与失败处理",
    "## 5. 工程图可选",
]

REQUIRED_TOOLS = [
    "sw_status",
    "sw_open",
    "sw_new",
    "sw_inspect",
    "sw_features",
    "sw_parameters",
    "sw_components",
    "sw_mass_properties",
    "sw_probe",
    "sw_edit",
    "sw_build",
    "sw_study",
    "sw_rebuild",
    "sw_assemble",
    "sw_interference",
    "sw_bom",
    "sw_drawing",
    "sw_export",
    "sw_save",
    "sw_close",
    "sw_view",
]

REQUIRED_PHRASES = [
    "请先手动打开 SolidWorks",
    "待人工核对",
    "≤ 1 mm",
    "不得虚构工具名或参数",
    "不要用 `overwrite: true`",
    '只有用户明确说“出图”或“工程图”时',
]

REQUIRED_EXAMPLE_FILES = [
    "examples/worm-gear-assembly/DSH_壳体.SLDPRT",
    "examples/worm-gear-assembly/DSH_蜗轮.SLDPRT",
    "examples/worm-gear-assembly/DSH_蜗杆.SLDPRT",
    "examples/worm-gear-assembly/DSH_壳体蜗轮蜗杆装配.SLDASM",
    "examples/worm-gear-assembly/preview.png",
    "examples/mounting-plate/DSH_安装板.SLDPRT",
    "examples/mounting-plate/preview.png",
]


def unquote(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def validate() -> list[str]:
    errors: list[str] = []

    skill = ROOT / "SKILL.md"
    if not skill.is_file():
        return ["SKILL.md is missing"]

    text = skill.read_text(encoding="utf-8")
    match = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", text, re.DOTALL)
    if not match:
        return ["SKILL.md must start with YAML frontmatter delimited by ---"]

    frontmatter = match.group(1)
    fields: dict[str, str] = {}
    for line in frontmatter.splitlines():
        if ":" not in line or line.startswith((" ", "\t")):
            continue
        key, value = line.split(":", 1)
        fields[key.strip()] = unquote(value)

    if fields.get("name") != EXPECTED_NAME:
        errors.append(f"name must be {EXPECTED_NAME!r}, got {fields.get('name')!r}")
    if fields.get("description") != EXPECTED_DESCRIPTION:
        errors.append("description does not match the required trigger text exactly")

    for heading in REQUIRED_HEADINGS:
        if heading not in text:
            errors.append(f"missing required heading: {heading}")
    for tool in REQUIRED_TOOLS:
        if f"`{tool}`" not in text:
            errors.append(f"missing real SolidWorks tool name: {tool}")
    for phrase in REQUIRED_PHRASES:
        if phrase not in text:
            errors.append(f"missing required rule text: {phrase}")

    for rel in REQUIRED_EXAMPLE_FILES:
        path = ROOT / rel
        if not path.is_file() or path.stat().st_size == 0:
            errors.append(f"missing or empty example asset: {rel}")

    for rel in (
        "examples/worm-gear-assembly/preview.png",
        "examples/mounting-plate/preview.png",
    ):
        path = ROOT / rel
        if path.is_file() and not path.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"):
            errors.append(f"not a PNG file: {rel}")

    for rel in ("README.md", "README.en.md", "LICENSE", "examples/worm-gear-assembly/README.md", "examples/mounting-plate/README.md"):
        if not (ROOT / rel).is_file():
            errors.append(f"missing documentation file: {rel}")

    return errors


if __name__ == "__main__":
    problems = validate()
    if problems:
        print("Validation failed:")
        for problem in problems:
            print(f" - {problem}")
        sys.exit(1)
    print(
        f"OK: {EXPECTED_NAME} frontmatter, "
        f"{len(REQUIRED_TOOLS)} real tool names, "
        f"{len(REQUIRED_HEADINGS)} required sections, and example assets are present."
    )
