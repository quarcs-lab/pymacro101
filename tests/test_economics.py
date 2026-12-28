"""The tests of the economic review: one file for each finding, in tests/economics/.

Each one failed before its point was corrected. Many hold the words of a graph: when you choose other words that are
right, change the test with them. Only the serious ones: pytest tests/test_economics.py -k "level1"
"""

import sys
from pathlib import Path

import pytest

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import economics_harness  # noqa: E402

FILES = sorted((HERE / "economics").glob("*.py"))


@pytest.mark.parametrize("file", FILES, ids=[f"level{f.read_text(encoding='utf-8')[8]}-{f.stem}" for f in FILES])
def test_the_economics(file):
    space = dict(vars(economics_harness)) | {"ROOT": str(economics_harness.REPO), "__name__": file.stem}
    exec(compile(file.read_text(encoding="utf-8"), str(file), "exec"), space)
    found = [one for name, one in space.items() if name.startswith("test_") and callable(one)]
    assert found
    for one in found:
        one()
