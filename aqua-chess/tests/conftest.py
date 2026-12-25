import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


@pytest.fixture
def sample() -> str:
    return (ROOT / "samples" / "immortal-game-1851.pgn").read_text(encoding="utf-8")


@pytest.fixture
def engine():
    from aquastudy.core.engine import Engine
    from aquastudy.paths import find_engine
    path = find_engine()
    if path is None:
        pytest.skip("Stockfish is not installed in engines/")
    instance = Engine(path)
    yield instance
    instance.close()
