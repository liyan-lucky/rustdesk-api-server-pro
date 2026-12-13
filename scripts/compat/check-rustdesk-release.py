#!/usr/bin/env python3
"""检查 RustDesk 官方稳定版，并记录兼容候选，不修改稳定兼容基线。"""

from __future__ import annotations

import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import NoReturn
from urllib.error import URLError
from urllib.request import Request, urlopen


API_URL = "https://api.github.com/repos/rustdesk/rustdesk/releases/latest"
VERSION_RE = re.compile(r"^v?(\d+)\.(\d+)\.(\d+)$")


def fail(message: str) -> NoReturn:
    print(f"ERR, -7001: RustDesk 官方版本检查失败：{message}", file=sys.stderr)
    raise SystemExit(1)


def parse_version(value: str) -> tuple[int, int, int]:
    match = VERSION_RE.fullmatch(value.strip())
    if not match:
        fail(f"版本号格式不受支持：{value!r}")
    return tuple(int(part) for part in match.groups())  # type: ignore[return-value]


def main() -> None:
    if len(sys.argv) != 3:
        fail("用法：check-rustdesk-release.sh <当前兼容清单> <检测结果 JSON>")

    current_path = Path(sys.argv[1])
    output_path = Path(sys.argv[2])
    if not current_path.is_file():
        fail(f"找不到当前兼容清单：{current_path}")

    try:
        current_manifest = json.loads(current_path.read_text(encoding="utf-8"))
        current_version = str(current_manifest["client"]["version"])
    except (OSError, json.JSONDecodeError, KeyError, TypeError) as exc:
        fail(f"无法读取当前兼容版本：{exc}")

    request = Request(
        API_URL,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "rustdesk-api-server-pro-compat-watch",
        },
    )
    try:
        with urlopen(request, timeout=30) as response:
            release = json.load(response)
    except (OSError, URLError, json.JSONDecodeError) as exc:
        fail(f"无法获取 GitHub 官方 release：{exc}")

    tag = str(release.get("tag_name") or "").strip()
    if not tag:
        fail("官方 release 未提供 tag_name")
    if release.get("draft") or release.get("prerelease"):
        fail(f"latest 返回了非稳定版本：{tag}")

    latest_version = parse_version(tag)
    current_numeric_version = parse_version(current_version)
    needs_update = latest_version > current_numeric_version

    result = {
        "source_repo": "rustdesk/rustdesk",
        "current_version": current_version,
        "needs_update": needs_update,
        "latest": {
            "tag": tag,
            "name": str(release.get("name") or tag),
            "published_at": str(release.get("published_at") or ""),
            "html_url": str(release.get("html_url") or ""),
            "body": str(release.get("body") or ""),
        },
        "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    outputs = {
        "latest_tag": tag,
        "current_version": current_version,
        "needs_update": str(needs_update).lower(),
    }
    github_output = os.environ.get("GITHUB_OUTPUT")
    if github_output:
        with open(github_output, "a", encoding="utf-8") as output:
            for name, value in outputs.items():
                output.write(f"{name}={value}\n")

    print(f"RustDesk 当前稳定兼容基线：{current_version}")
    print(f"RustDesk 官方最新稳定版：{tag}")
    print(f"发现更新：{str(needs_update).lower()}")


if __name__ == "__main__":
    main()
