#!/usr/bin/env python3
"""测试 RustDesk 兼容巡检脚本中的版本和源码差异解析。"""

from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path
from types import ModuleType


ROOT = Path(__file__).resolve().parents[2]


def load_script(name: str, path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"无法加载测试脚本：{path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


release = load_script(
    "check_rustdesk_release",
    ROOT / "scripts/compat/check-rustdesk-release.py",
)
analyzer = load_script(
    "analyze_rustdesk_release",
    ROOT / "scripts/compat/analyze-rustdesk-release.py",
)


class ReleaseVersionTests(unittest.TestCase):
    def test_parse_semver_with_optional_v_prefix(self) -> None:
        self.assertEqual(release.parse_version("1.5.5"), (1, 5, 5))
        self.assertEqual(release.parse_version("v1.5.5"), (1, 5, 5))

    def test_reject_prerelease_tag(self) -> None:
        with self.assertRaises(SystemExit):
            release.parse_version("1.5.5-rc.1")


class SourceDiffParsingTests(unittest.TestCase):
    def test_parse_renames_and_changed_paths(self) -> None:
        changes = "M\tsrc/client.rs\nR100\told.rs\tnew.rs\nA\tsrc/new.rs\n"
        self.assertEqual(
            analyzer.parse_changed_paths(changes),
            ["new.rs", "old.rs", "src/client.rs", "src/new.rs"],
        )

    def test_exclude_test_sources(self) -> None:
        self.assertTrue(analyzer.is_test_source("src/tests/sync.rs"))
        self.assertTrue(analyzer.is_test_source("src/hbbs_http/sync_test.rs"))
        self.assertFalse(analyzer.is_test_source("src/hbbs_http/sync.rs"))

    def test_read_api_matrix_status(self) -> None:
        matrix = "| 类型 | 方法 | 路径 | 鉴权 | 状态 | 说明 |\n"
        matrix += "| 连接授权 | POST | `/api/switch-grant` | 待验证 | 计划 | 签名 |\n"
        self.assertEqual(
            analyzer.get_api_matrix_status("/api/switch-grant", matrix),
            "计划",
        )

    def test_normalize_markdown_line_endings(self) -> None:
        value = "第一行\r\n第二行\r第三行\n"
        self.assertEqual(
            analyzer.normalize_markdown_line_endings(value),
            "第一行\n第二行\n第三行\n",
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
