import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from config.loader import load_tools_schema


@pytest.fixture(autouse=True)
def clear_tools_schema_cache():
    load_tools_schema.cache_clear()
    yield
    load_tools_schema.cache_clear()

