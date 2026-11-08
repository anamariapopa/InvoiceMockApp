from __future__ import annotations

import json

from .ui_registry import get_registry_dump


if __name__ == '__main__':
    print(json.dumps(get_registry_dump(), indent=2))
