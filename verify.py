"""Recompute the published aggregate results. Python 3.9+, standard library."""
import csv
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent
with (ROOT / "runs.csv").open(encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))


def total(group, key):
    return sum(int(r[key]) for r in group)


def require(condition, message):
    if not condition:
        raise ValueError(message)


require(len(rows) == 40, "expected 33 probes, one warmup and six full runs")
require(len({(r["tag"], r["turn"]) for r in rows}) == len(rows), "duplicate run")
for r in rows:
    measured = 1000 * int(r["generated"]) / int(r["ms"])
    require(abs(measured - float(r["engine_tps"])) < 0.051, "decode rate mismatch")
    require(0 <= int(r["accepted"]) <= int(r["drafted"]), "draft count mismatch")

print("Start: mean of per-prompt initial rates; acceptance: pure reasoning samples only")
for tag in dict.fromkeys(r["tag"] for r in rows if r["kind"] == "probe"):
    probes = [r for r in rows if r["tag"] == tag and r["kind"] == "probe"]
    require(len(probes) == 3, "expected three probes per tag")
    pure = [r for r in probes if r["pure"] == "1"]
    accept = 100 * total(pure, "accepted") / total(pure, "drafted")
    start = mean(float(r["initial10_tps"]) for r in probes)
    print(f"{tag:12s} {start:5.1f} tok/s  {accept:4.1f}% ({len(pure)} pure)")

print("\nLong: generated tokens / total decode time; external checks; self-tests")
expected = {"longOld": (71.1, 1645, 0), "longIQmid": (66.9, 1572, 1),
            "longXLmid": (59.8, 1610, 0)}
for tag, target in expected.items():
    group = [r for r in rows if r["tag"] == tag]
    require([r["turn"] for r in group] == ["5", "6"], "missing long turn")
    require(all(r["stop"] == "stop" for r in group), "unfinished long turn")
    require(total(group, "checks") == 1645, "wrong check count")
    rate = 1000 * total(group, "generated") / total(group, "ms")
    results = (round(rate, 1), total(group, "passed"), total(group, "self_pass"))
    require(results == target, f"{tag} differs from README")
    duration = sum(float(r["seconds"]) for r in group)
    print(f"{tag:12s} {rate:5.1f} tok/s  {results[1]}/1645  {results[2]}/2  {duration:.1f}s")

