"""패키징 매니페스트 버전 동기화 — 결정적, CI에서 항상 실행.

SKILL.md frontmatter가 런타임 SSOT다. Claude 배포 매니페스트
(`.claude-plugin/plugin.json`)가 런타임 SSOT와 어긋나지 않도록 검증한다.
dstack 포크는 매니페스트 버전 뒤에 `-dstack.N` 을 붙이므로 그 접미사는 떼고 비교한다.

이 테스트는 그 누락을 사람의 체크리스트 대신 코드가 막는다 —
`build_quick_rules.py --check`가 룰북 drift를 막는 것과 같은 방식.

`python3 -m unittest` 또는 pytest 양쪽에서 동작.
"""
from __future__ import annotations

import json
import os
import re
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.abspath(os.path.join(_HERE, ".."))
_SKILL = os.path.join(_ROOT, "skills", "humanize-korean", "SKILL.md")
_CLAUDE_PLUGIN = os.path.join(_ROOT, ".claude-plugin", "plugin.json")

# frontmatter의 version 한 줄. PyYAML 의존을 만들지 않기 위해 직접 뽑는다
# (이 레포는 stdlib only).
_VERSION_RE = re.compile(r'^version:\s*"?([0-9]+\.[0-9]+\.[0-9]+)"?\s*$', re.M)
_FORK_SUFFIX_RE = re.compile(r"-dstack\.[0-9]+$")


def _read(path: str) -> str:
    with open(path, encoding="utf-8") as f:
        return f.read()


def skill_version() -> str:
    """런타임 SSOT — SKILL.md frontmatter의 version."""
    head = _read(_SKILL).split("---", 2)[1]
    match = _VERSION_RE.search(head)
    if not match:
        raise AssertionError(f"SKILL.md frontmatter에서 version을 찾지 못함: {_SKILL}")
    return match.group(1)


class ManifestVersionSyncTests(unittest.TestCase):
    def setUp(self) -> None:
        self.expected = skill_version()

    def test_claude_plugin_json_matches_skill(self) -> None:
        actual = json.loads(_read(_CLAUDE_PLUGIN))["version"]
        self.assertEqual(
            _FORK_SUFFIX_RE.sub("", actual),
            self.expected,
            f".claude-plugin/plugin.json version={actual} != SKILL.md {self.expected} "
            f"— 함께 갱신할 것",
        )


class ManifestDescriptionTests(unittest.TestCase):
    """은퇴한 아키텍처를 광고하고 있지 않은지 — 마켓플레이스 노출 문구 검사."""

    # v2.1에서 은퇴한 5인 파이프라인. 설치 사용자가 첫 화면에서 보는 문구라
    # 남아 있으면 실제 동작(route_hint 3경로)과 어긋난다.
    RETIRED_TERMS = ("5인 파이프라인", "strict 5인")

    def test_no_retired_architecture_terms(self) -> None:
        desc = json.loads(_read(_CLAUDE_PLUGIN))["description"]
        hits = [t for t in self.RETIRED_TERMS if t in desc]
        self.assertEqual(hits, [], f".claude-plugin/plugin.json에 은퇴한 구조 표기 잔존: {hits}")


if __name__ == "__main__":
    unittest.main()
