<div align="center">

<img src="assets/banner.svg" alt="RankPerturbAtlas · Compare ranked retrieval lists after a controlled perturbation." width="100%">

**Protect the first search result even when the top four are unchanged as a set.**

<img src="assets/badges.svg" alt="Python 3.11+, no dependencies, v0.1.0, Ruff 0.17.8, 0BSD" height="22">

**English** · [简体中文](README.zh-CN.md) · [Actions](https://github.com/llwwx/RankPerturbAtlas/actions/workflows/ci.yml)

[Quick start](#quick-start) · [Integration](#integration) · [Input and output](#input-and-output) · [CLI reference](#cli-reference) · [Development](#development)

</div>

**One-minute check** · Python 3.11+ · Run from the checkout · Standard library only

Swapping `a` and `b` keeps top-4 retention at 1. A product showing one answer still changes what users see. Require full overlap at depth 1 and depth 2.

```bash
python rankperturbatlas.py examples/cutoffs.json --json
```

[Input](examples/cutoffs.json) → [Full report](examples/cutoffs.report.json) · `REVIEW` · exit `1`.

Reported `summary`

```json
{"k":4,"retention":1.0,"rbo":0.9,"shared_kendall_tau":0.6666666666666667,"failed_cutoffs":1}
```

## How to read the cutoff chart

Each `cutoffs` entry gives a unique integer `depth` from 1 to `k` and a `min_overlap` from 0 to 1. Overlap counts shared IDs in the two prefixes divided by depth. The example scores 0 at depth 1 and 1 at depth 2. The chart draws each floor as a ring. Orange signals a missed floor.

A pass requires every configured floor and the original top-k `min_overlap`. Equality passes. `details.cutoffs` is sorted by depth. Use the separate Kendall measure for reordering within the shared set. These scores measure retrieval stability, not relevance.

Open the [interactive demo](demo/index.html) locally and select **Cutoffs** to edit and rerun this case.

## Why RankPerturbAtlas?

- The top result changes.
- Shared documents reverse order.
- The result set loses an item.

<img src="assets/concept.svg" alt="Compare clean and flagged examples · retention" width="100%">

## Quick start

[Watch the walkthrough](assets/walkthrough.mp4) · 13.5 seconds, silent with English captions.

Open [demo/index.html](demo/index.html) locally in your browser. Select either fixture or edit the input.

Run the script directly from the checkout with **Python 3.11+**. The runtime uses only the standard library.

```bash
python rankperturbatlas.py examples/clean.json
python -m pip install .
rankperturbatlas examples/clean.json --json
```

The next command intentionally exits with code 1. Inspect the report to see why the example needs review.

```bash
rankperturbatlas examples/flagged.json
```

<img src="assets/demo.svg" alt="RankPerturbAtlas terminal output for both fixtures, exit codes 0 and 1" width="100%">

## How it works

Measure top-k retention and rank-biased overlap (finite extrapolated version), plus Kendall tau on shared IDs (explicitly conditional on intersection). Show losses at each prefix, not only the final overlap.

## Integration

### A single change that triggers review

Modify the passing example in memory. The original file stays intact.

```python
import json
from pathlib import Path
from rankperturbatlas import analyze

path = Path("examples/clean.json")
payload = json.loads(path.read_text(encoding="utf-8"))
assert analyze(payload, path.parent)["ok"]
payload["after"] = ["x", "y", "d", "c"]
report = analyze(payload, path.parent)
assert not report["ok"]
print(report["summary"])
```

Expected summary

```json
{
  "k": 4,
  "retention": 0.5,
  "rbo": 0.3645,
  "shared_kendall_tau": -1.0
}
```

### CI check

After installation, use a passing fixture for the job and save the JSON for inspection. Replace the path with your input to enforce the same check.

```bash
rankperturbatlas examples/clean.json --json > report.json
```

## Input and output

before/after arrays of unique nonempty IDs (1–2000 each), k positive bounded by both lengths, persistence in (0,1), min_overlap [0,1].

The table describes [clean.json](examples/clean.json) and [flagged.json](examples/flagged.json). Counts in parentheses give collection sizes. A dash marks an omitted field.

| Input field | clean | flagged |
| --- | --- | --- |
| `before` | array (4) | array (4) |
| `after` | array (4) | array (4) |
| `k` | `4` | `4` |
| `persistence` | `0.9` | `0.9` |
| `min_overlap` | `0.75` | `0.75` |

The report contains `schema_version`, a boolean `ok`, measures in `summary` and supporting evidence in `details`.

| Summary field | clean | flagged |
| --- | --- | --- |
| `k` | `4` | `4` |
| `retention` | `1.0` | `0.5` |
| `rbo` | `0.973` | `0.4365` |
| `shared_kendall_tau` | `0.6666666666666667` | `-1.0` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## CLI reference

```text
rankperturbatlas [-h] [--version] [--json] input
```

Use `--json` for structured output, `--version` for the installed version and `-h` for help.

| Exit | Meaning |
| ---: | --- |
| 0 | The input passed the configured check. |
| 1 | A valid input needs review. Inspect `details`. |
| 2 | Usage or input error. Read stderr before retrying. |

## Scope and limits

Stability is not relevance. RBO is equal-depth top-k extrapolation. Kendall is null for fewer than two common documents; missing items are captured by retention/RBO instead.

## References

RBO is the established measure from [Webber, Moffat and Zobel (2010)](https://www.codalism.com/research/papers/wmz10_tois.pdf). This tool uses the equal-depth finite extrapolation and explicitly conditions rank correlation on retained documents.

## Development

The [workflow](.github/workflows/ci.yml) checks Python 3.11 and 3.12 on Linux, Windows and macOS. In a fresh environment, run these commands from the repository root in Bash.

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[Tests](tests/) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

## License

[Zero-Clause BSD (0BSD)](LICENSE)
