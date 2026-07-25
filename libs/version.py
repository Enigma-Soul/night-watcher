"""版本号读取：以 pyproject.toml 为唯一来源。

开发态读源码根下 ``pyproject.toml``；打包态读 ``sys._MEIPASS`` 下的
``pyproject.toml``（由 PyInstaller ``--add-data`` 打入）。两者均不可得时
回退占位符，避免阻断关于对话框。
"""

from __future__ import annotations

import sys
import tomllib
from pathlib import Path

_FALLBACK = "0.0.0"


def get_version() -> str:
    """返回 pyproject.toml 的版本号；读不到回退占位符。"""
    candidates: list[Path] = []
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        candidates.append(Path(meipass) / "pyproject.toml")
    # 开发态：libs/version.py 上两级 = 项目根
    candidates.append(Path(__file__).resolve().parent.parent / "pyproject.toml")
    for p in candidates:
        if p.exists():
            try:
                with open(p, "rb") as f:
                    return tomllib.load(f)["project"]["version"]
            except (OSError, KeyError, tomllib.TOMLDecodeError):
                pass
    return _FALLBACK
