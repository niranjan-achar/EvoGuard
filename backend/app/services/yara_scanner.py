from __future__ import annotations

from pathlib import Path

import yara
from app.core.config import get_settings

_compiled_rules: yara.Rules | None = None


def _load_rules() -> yara.Rules | None:
    settings = get_settings()
    rules_path = Path(settings.yara_rules_path)
    if not rules_path.exists():
        return None
    return yara.compile(filepath=str(rules_path))


def get_compiled_rules() -> yara.Rules | None:
    global _compiled_rules
    if _compiled_rules is None:
        _compiled_rules = _load_rules()
    return _compiled_rules


def scan_file(file_path: Path) -> list[str]:
    rules = get_compiled_rules()
    if rules is None:
        return []

    matches = rules.match(str(file_path))
    return [match.rule for match in matches]
