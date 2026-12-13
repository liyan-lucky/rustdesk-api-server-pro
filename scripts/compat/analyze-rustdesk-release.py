#!/usr/bin/env python3
"""比较 RustDesk 两个官方 tag，生成待验证候选及源码差异报告。"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Iterable, NoReturn


TAG_RE = re.compile(r"^v?\d+\.\d+\.\d+$")
HOTSPOT_RE = re.compile(
    r"api|auth|login|oidc|oauth|address|device|switch|trusted|sync|hbbs_http|"
    r"client\.rs|ipc\.rs|config|sysinfo|license|pro",
    re.IGNORECASE,
)
API_PATH_RE = re.compile(r"/(?:api|admin|lic)/[A-Za-z0-9._~!$&'()*+,;=:@%{}\-/]+")
SOURCE_EXTENSIONS = {".rs", ".dart", ".cpp", ".cc", ".h", ".hpp"}
TEST_PATH_PARTS = {"test", "tests", "fixtures", "benches", "benchmark"}


def fail(message: str) -> NoReturn:
    print(f"ERR, -7002: RustDesk 差异分析失败：{message}", file=sys.stderr)
    raise SystemExit(1)


def run_git(repo: Path, args: list[str], *, capture: bool = True) -> str:
    result = subprocess.run(
        ["git", "-C", str(repo), *args],
        check=False,
        stdout=subprocess.PIPE if capture else None,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if result.returncode:
        error = (result.stderr or "git 命令失败").strip()
        fail(error)
    return result.stdout or ""


def validate_tag(tag: str) -> None:
    if not TAG_RE.fullmatch(tag):
        fail(f"tag 格式不受支持：{tag!r}")


def ensure_source_repo(
    source_repo: Path | None, base_tag: str, latest_tag: str
) -> tuple[Path, tempfile.TemporaryDirectory[str] | None]:
    if source_repo is not None:
        repo = source_repo.resolve()
        if not (repo / ".git").exists():
            fail(f"指定的上游源码目录不是 Git 仓库：{repo}")
        for tag in (base_tag, latest_tag):
            run_git(repo, ["rev-parse", "--verify", f"refs/tags/{tag}"])
        return repo, None

    temporary_root = os.environ.get("RUSTDESK_COMPAT_TEMP_DIR") or os.environ.get("RUNNER_TEMP")
    if not temporary_root and os.name == "nt":
        temporary_root = str(Path(__file__).resolve().parents[3] / "99_temp")
    if temporary_root:
        Path(temporary_root).mkdir(parents=True, exist_ok=True)
    temporary_directory = tempfile.TemporaryDirectory(
        prefix="rustdesk-compat-", dir=temporary_root
    )
    repo = Path(temporary_directory.name) / "rustdesk"
    result = subprocess.run(
        ["git", "init", "--quiet", str(repo)],
        check=False,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    if result.returncode:
        fail((result.stderr or "无法初始化上游源码目录").strip())
    run_git(repo, ["remote", "add", "origin", "https://github.com/rustdesk/rustdesk.git"])
    for tag in (base_tag, latest_tag):
        run_git(
            repo,
            [
                "fetch",
                "--quiet",
                "--filter=blob:none",
                "--no-tags",
                "--depth=1",
                "origin",
                f"refs/tags/{tag}:refs/tags/{tag}",
            ],
        )
    # 保留临时目录对象，直到调用方完成源码比较。
    return repo, temporary_directory


def parse_changed_paths(output: str) -> list[str]:
    paths: list[str] = []
    for line in output.splitlines():
        fields = line.split("\t")
        if len(fields) >= 3 and fields[0].startswith("R"):
            paths.extend(fields[1:3])
        elif len(fields) >= 2:
            paths.append(fields[-1])
    return sorted(set(paths))


def is_test_source(path: str) -> bool:
    parts = [part.lower() for part in Path(path).parts]
    return any(part in TEST_PATH_PARTS for part in parts) or any(
        part.endswith(("_test.rs", "_test.dart", "_test.cpp")) for part in parts
    )


def collect_api_path_changes(repo: Path, base_tag: str, latest_tag: str, files: Iterable[str]) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    source_files = [
        path
        for path in files
        if Path(path).suffix.lower() in SOURCE_EXTENSIONS and not is_test_source(path)
    ]
    relevant_files = [path for path in source_files if HOTSPOT_RE.search(path)]
    if not relevant_files:
        return [], []

    patch = run_git(
        repo,
        ["diff", "--unified=0", base_tag, latest_tag, "--", *relevant_files],
    )
    added: set[tuple[str, str]] = set()
    removed: set[tuple[str, str]] = set()
    current_file = ""
    for line in patch.splitlines():
        if line.startswith("+++ b/"):
            current_file = line[6:]
            continue
        if line.startswith("--- a/") or line.startswith("@@"):
            continue
        if not line.startswith(("+", "-")):
            continue
        paths = {
            match.group(0).rstrip(".,;:)>]}\"'")
            for match in API_PATH_RE.finditer(line[1:])
        }
        destination = added if line.startswith("+") else removed
        destination.update((current_file, path) for path in paths)
    return (
        [{"file": file, "path": path} for file, path in sorted(added)],
        [{"file": file, "path": path} for file, path in sorted(removed)],
    )


def markdown_list(items: list[str], limit: int = 150) -> str:
    if not items:
        return "- 未发现匹配项。\n"
    result = "".join(f"- `{item}`\n" for item in items[:limit])
    if len(items) > limit:
        result += f"- 其余 {len(items) - limit} 项未展开。\n"
    return result


def normalize_markdown_line_endings(value: str) -> str:
    return value.replace("\r\n", "\n").replace("\r", "\n")


def api_changes_section(items: list[dict[str, str]]) -> str:
    if not items:
        return "- 未检测到增删的字面 API 路径。该扫描无法识别动态拼接路径或纯请求/响应字段变化。\n"
    return "".join(
        f"- `{item['path']}`（`{item['file']}`；API 矩阵状态：{item['matrix_status']}）\n"
        for item in items[:100]
    )


def get_api_matrix_status(path: str, api_matrix: str) -> str:
    endpoint = f"`{path}`"
    for line in api_matrix.splitlines():
        if endpoint not in line or not line.lstrip().startswith("|"):
            continue
        columns = [column.strip() for column in line.strip().strip("|").split("|")]
        if len(columns) >= 5:
            return columns[4]
        return "已登记，状态未识别"
    return "未登记"


def main() -> None:
    if len(sys.argv) not in (8, 9):
        fail(
            "用法：extract-api-hints.sh <基线 tag> <最新 tag> <检测 JSON> "
            "<当前清单> <API 矩阵> <候选目录> <报告目录> [上游源码目录]"
        )

    base_tag, latest_tag = sys.argv[1:3]
    detected_path = Path(sys.argv[3])
    current_manifest_path = Path(sys.argv[4])
    api_matrix_path = Path(sys.argv[5])
    candidate_dir = Path(sys.argv[6])
    report_dir = Path(sys.argv[7])
    source_repo = Path(sys.argv[8]) if len(sys.argv) == 9 else None
    validate_tag(base_tag)
    validate_tag(latest_tag)

    try:
        detected = json.loads(detected_path.read_text(encoding="utf-8"))
        manifest = json.loads(current_manifest_path.read_text(encoding="utf-8"))
        api_matrix = api_matrix_path.read_text(encoding="utf-8")
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"读取检测结果或兼容清单失败：{exc}")

    if str(detected.get("latest", {}).get("tag", "")) != latest_tag:
        fail("命令行 tag 与检测结果中的 latest.tag 不一致")
    if str(detected.get("current_version", "")) != str(manifest["client"]["version"]):
        fail("检测结果的兼容基线与当前清单不一致")

    repo, temporary_directory = ensure_source_repo(source_repo, base_tag, latest_tag)
    base_commit = run_git(repo, ["rev-parse", f"refs/tags/{base_tag}"]).strip()
    latest_commit = run_git(repo, ["rev-parse", f"refs/tags/{latest_tag}"]).strip()
    changed = parse_changed_paths(
        run_git(repo, ["diff", "--name-status", "--find-renames", base_tag, latest_tag])
    )
    hotspot_files = [
        path for path in changed if HOTSPOT_RE.search(path) and not is_test_source(path)
    ]
    added_api, removed_api = collect_api_path_changes(repo, base_tag, latest_tag, changed)
    for item in [*added_api, *removed_api]:
        item["matrix_status"] = get_api_matrix_status(item["path"], api_matrix)

    release = detected["latest"]
    candidate = {
        "source_repo": "rustdesk/rustdesk",
        "baseline": {
            "tag": base_tag,
            "compatibility_status": "stable",
            "release_date": str(manifest.get("client", {}).get("release_date", "")),
        },
        "candidate": {
            "tag": latest_tag,
            "name": str(release.get("name") or latest_tag),
            "published_at": str(release.get("published_at") or ""),
            "html_url": str(release.get("html_url") or ""),
            "status": "pending_validation",
            "compatibility_claimed": False,
        },
        "source_comparison": {
            "base_commit": base_commit,
            "latest_commit": latest_commit,
            "changed_file_count": len(changed),
            "hotspot_files": hotspot_files,
            "added_api_paths": added_api,
            "removed_api_paths": removed_api,
        },
        "release_notes": str(release.get("body") or ""),
        "review_checklist": [
            "对照 API 矩阵和上游源码确认请求/响应变化",
            "为新增或变更接口实现协议与鉴权验证",
            "运行后端单元测试、构建和兼容 smoke",
            "使用官方桌面客户端验证登录、地址簿、设备和会话流程",
            "完成以上验证后再更新稳定兼容基线",
        ],
    }

    candidate_dir.mkdir(parents=True, exist_ok=True)
    report_dir.mkdir(parents=True, exist_ok=True)
    candidate_path = candidate_dir / f"rustdesk-{latest_tag}.json"
    report_path = report_dir / f"rustdesk-{latest_tag}.md"
    candidate_path.write_text(
        json.dumps(candidate, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    compare_url = f"https://github.com/rustdesk/rustdesk/compare/{base_tag}...{latest_tag}"
    notes = normalize_markdown_line_endings(str(release.get("body") or "")).strip()
    notes = notes or "官方 release 未附发布说明。"
    report = f"""# RustDesk {latest_tag} 兼容更新候选

> 自动生成的待验证候选，不代表本项目已兼容该版本。当前稳定基线保持 `{base_tag}`。

## 官方发布

- 版本：[{release.get('name') or latest_tag}]({release.get('html_url') or compare_url})
- 发布时间：{release.get('published_at') or '未知'}
- 源码对比：[{base_tag}...{latest_tag}]({compare_url})
- RustDesk 源码文件变化：{len(changed)} 个
- 与 API、认证、登录、设备、配置或同步相关的文件：{len(hotspot_files)} 个

## 官方发布说明

{notes}

## 疑似新增 API 路径

{api_changes_section(added_api)}
## 疑似移除 API 路径

{api_changes_section(removed_api)}
## 重点变更文件

{markdown_list(hotspot_files)}
## 评审和验证清单

- [ ] 对照 `docs/API_MATRIX.md` 和上游源码确认请求/响应变化。
- [ ] 为新增或变更接口实现协议与鉴权验证。
- [ ] 运行后端单元测试、构建和兼容 smoke。
- [ ] 使用官方桌面客户端验证登录、地址簿、设备和会话流程。
- [ ] 完成验证后，再把兼容基线提升到 `{latest_tag}`。

## 扫描边界

本报告只提取源码差异中的字面 API 路径，并按文件名筛选重点源码。它不会完整推断动态拼接路径、字段语义或服务端行为，必须结合源码和客户端实测审核。
"""
    report_path.write_text(report, encoding="utf-8")
    print(f"候选清单：{candidate_path}")
    print(f"差异报告：{report_path}")


if __name__ == "__main__":
    main()
