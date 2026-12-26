"""Check that all translation files contain the same keys as en.json."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
COMPONENTS_DIR = ROOT / "custom_components"


def flatten_keys(data: dict[str, Any], prefix: str = "") -> set[str]:
    """Return all leaf translation keys as dotted paths."""
    keys: set[str] = set()
    for key, value in data.items():
        full_key = f"{prefix}.{key}" if prefix else key
        if isinstance(value, dict):
            keys.update(flatten_keys(value, full_key))
        else:
            keys.add(full_key)
    return keys


def check_translations(component: Path) -> list[str]:
    """Return translation key parity errors for an integration."""
    translations_dir = component / "translations"
    english_file = translations_dir / "en.json"
    if not english_file.is_file():
        return []

    english_keys = flatten_keys(json.loads(english_file.read_text(encoding="utf-8")))
    errors: list[str] = []

    for translation_file in sorted(translations_dir.glob("*.json")):
        if translation_file == english_file:
            continue
        translation_keys = flatten_keys(
            json.loads(translation_file.read_text(encoding="utf-8"))
        )
        relative_path = translation_file.relative_to(ROOT)
        missing = sorted(english_keys - translation_keys)
        extra = sorted(translation_keys - english_keys)
        if missing:
            errors.append(f"{relative_path} is missing keys from en.json:")
            errors.extend(f"  - {key}" for key in missing)
        if extra:
            errors.append(f"{relative_path} has keys not present in en.json:")
            errors.extend(f"  - {key}" for key in extra)

    return errors


def main() -> int:
    """Validate all integration translation files."""
    errors: list[str] = []
    for component in sorted(COMPONENTS_DIR.glob("*/")):
        errors.extend(check_translations(component))

    if errors:
        print("Translation files are out of sync with en.json:")
        print("\n".join(errors))
        return 1

    print("All translation files match en.json.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
