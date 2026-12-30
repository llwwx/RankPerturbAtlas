"""Compare ranked retrieval lists after a controlled perturbation."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

__version__ = "0.1.0"


def num(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("expected finite number")
    return float(value)


def integer(value, lo, hi):
    if isinstance(value, bool) or not isinstance(value, int) or not lo <= value <= hi:
        raise ValueError(f"expected integer between {lo} and {hi}")
    return value


def rows(data, key):
    value = data[key]
    if not isinstance(value, list) or any(not isinstance(row, dict) for row in value):
        raise ValueError(f"{key} must be a list of objects")
    return value


def report(ok, summary, details):
    return {"schema_version": 1, "ok": bool(ok), "summary": summary, "details": details}


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _finite_float(value):
    parsed = float(value)
    if not math.isfinite(parsed):
        raise ValueError(f"number out of range: {value}")
    return parsed


def _constant(value):
    raise ValueError(f"invalid JSON constant: {value}")


PROJECT = "RankPerturbAtlas"
TAGLINE = "Compare ranked retrieval lists after a controlled perturbation."


def _prefix_checks(data, prefix):
    """Compare overlap at explicit user-visible cutoffs, independently of top-k."""
    limits = {}
    for item in rows(data, "cutoffs"):
        depth = integer(item["depth"], 1, len(prefix))
        minimum = num(item["min_overlap"])
        if depth in limits or not 0 <= minimum <= 1:
            raise ValueError("duplicate depth or invalid cutoff overlap")
        limits[depth] = minimum
    if not limits:
        raise ValueError("cutoffs must contain at least one depth")
    return [
        {**prefix[d - 1], "minimum": floor, "pass": prefix[d - 1]["overlap"] >= floor}
        for d, floor in sorted(limits.items())
    ]


def analyze(data, base_dir):
    a = data["before"]
    b = data["after"]
    p = num(data.get("persistence", 0.9))
    minimum = num(data["min_overlap"])
    for rr in (a, b):
        if (
            not isinstance(rr, list)
            or not 1 <= len(rr) <= 2000
            or any(not isinstance(x, str) or not x for x in rr)
            or len(set(rr)) != len(rr)
        ):
            raise ValueError("invalid rank list")
    k = integer(data["k"], 1, min(len(a), len(b)))
    if not 0 < p < 1 or not 0 <= minimum <= 1:
        raise ValueError("invalid persistence or threshold")
    aa = a[:k]
    bb = b[:k]
    sa = set()
    sb = set()
    prefix = []
    shared = 0
    rbo = 0
    for i, (x, y) in enumerate(zip(aa, bb, strict=True), 1):
        # A shared item enters the intersection at the later of its two ranks.
        shared += (x in sb) + (y in sa) + (x == y)
        sa.add(x)
        sb.add(y)
        o = shared / i
        prefix.append({"depth": i, "overlap": o})
        rbo += (1 - p) * o * p ** (i - 1)
    rbo += prefix[-1]["overlap"] * p**k
    common = [x for x in aa if x in sb]
    pos = {x: i for i, x in enumerate(bb)}
    inversions = sum(pos[x] > pos[y] for i, x in enumerate(common) for y in common[i + 1 :])
    pairs = len(common) * (len(common) - 1) // 2
    tau = 1 - 2 * inversions / pairs if pairs else None
    top = prefix[-1]["overlap"]
    result = report(
        top >= minimum,
        {"k": k, "retention": top, "rbo": rbo, "shared_kendall_tau": tau},
        {
            "lost": [x for x in aa if x not in sb],
            "gained": [x for x in bb if x not in sa],
            "prefix": prefix,
            "common_pairs": pairs,
            "inversions": inversions,
        },
    )
    if "cutoffs" in data:
        checks = _prefix_checks(data, prefix)
        failures = sum(not item["pass"] for item in checks)
        result["summary"]["failed_cutoffs"] = failures
        result["details"]["cutoffs"] = checks
        result["ok"] = result["ok"] and not failures
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=TAGLINE)
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("input", type=Path, help="UTF-8 JSON input")
    parser.add_argument("--json", action="store_true", help="machine-readable JSON")
    ns = parser.parse_args(argv)
    try:
        data = json.loads(
            ns.input.read_text(encoding="utf-8"),
            object_pairs_hook=_object,
            parse_constant=_constant,
            parse_float=_finite_float,
        )
        if not isinstance(data, dict):
            raise ValueError("input must be JSON object")
        result = analyze(data, ns.input.parent)
        rendered = json.dumps(result, ensure_ascii=True, allow_nan=False, indent=2)
    except (ValueError, KeyError, TypeError, ArithmeticError, OSError, RecursionError) as exc:
        print(f"input error: {exc}", file=sys.stderr)
        return 2
    if ns.json:
        print(rendered)
    else:
        print(f"{PROJECT}  |  {'PASS' if result['ok'] else 'REVIEW'}")
        for key, val in result["summary"].items():
            print(f"  {key:<26} {val}")
        print("  use --json for diagnostic details")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
