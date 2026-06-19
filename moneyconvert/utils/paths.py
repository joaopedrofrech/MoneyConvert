from __future__ import annotations

import sys
from pathlib import Path


def resource_path(relative_path: str) -> Path:
    # localiza recursos tanto no projeto quanto no aplicativo empacotado
    bundle_root = getattr(sys, "_MEIPASS", None)
    if bundle_root:
        return Path(bundle_root) / relative_path
    return Path(__file__).resolve().parents[2] / relative_path


def user_data_dir() -> Path:
    # escolhe uma pasta persistente adequada ao sistema operacional
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "MoneyConvert"
    return Path.home() / ".moneyconvert"
