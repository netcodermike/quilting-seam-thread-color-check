"""Exercise the documented CLI with a real fixture and targeted edge cases."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent


def invoke(path):
    return subprocess.run([sys.executable, "-X", "utf8", "app.py", str(path), "--json"], cwd=ROOT,
                          text=True, capture_output=True, encoding="utf-8", timeout=15)


def rejects(payload):
    with TemporaryDirectory() as temporary:
        path = Path(temporary) / "bad.json"
        path.write_text(json.dumps(payload), encoding="utf-8")
        result = invoke(path)
        assert result.returncode == 2 and "error:" in result.stderr.lower(), result


sample = invoke("sample.json")
assert sample.returncode == 0, sample.stderr
report = json.loads(sample.stdout)
rejects([])

from core import analyze

assert report["panels"] == 3 and report["mismatches"] == 2 and report["unpaired"] == 2
assert [(seam["panel"], seam["neighbor"], seam["edge"]) for seam in report["seams"]] == [
    ("A", "B", "east"), ("A", "C", "south"),
]
assert [seam["mismatches"][0]["at"] for seam in report["seams"]] == [2, 2]
panel = json.loads((ROOT / "sample.json").read_text(encoding="utf-8"))["panels"][0]
assert analyze({"panels": [panel, dict(panel, id="E", row=10)]})["seams"] == []
rejects({"panels": [panel, dict(panel, id="Same cell")]})
rejects({"panels": [dict(panel, west=["teal"])]})

print("Synthetic sample and edge cases passed.")

root = Path(__file__).resolve().parent
with TemporaryDirectory() as directory:
    path = Path(directory) / "case.json"
    data = json.loads((root / "sample.json").read_text(encoding="utf-8"))
    data.update({'panels': [{'row': 0, 'col': 0, 'id': 'p0', 'north': ['A'], 'south': ['A'], 'east': ['B'], 'west': ['A']}, {'row': 0, 'col': 1, 'id': 'p1', 'north': ['A'], 'south': ['A'], 'east': ['B'], 'west': ['A']}]})
    path.write_text(json.dumps(data), encoding="utf-8-sig")
    args = [sys.executable, "app.py"] + [str(path)]
    text = subprocess.check_output(args, cwd=root, timeout=30)
    assert b"Problem seams:" in text
    args.append("--json")
    actual = json.loads(subprocess.check_output(args, cwd=root, timeout=30))
    assert actual["problem_seams"] == 1, actual

    data.update({'panels': []})
    path.write_text(json.dumps(data), encoding="utf-8")
    bad = subprocess.run(args, cwd=root, capture_output=True, timeout=30)
    assert bad.returncode == 2 and bad.stderr and not bad.stdout, bad
print("problem_seams and input validation passed.")
