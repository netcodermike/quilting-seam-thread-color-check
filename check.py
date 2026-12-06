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
