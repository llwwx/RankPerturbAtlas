# RankPerturbAtlas

**Compare ranked retrieval lists after a controlled perturbation.**

![Actual fixture results](assets/demo.svg)

[中文说明](README.zh-CN.md) · [Input examples](examples/) · [Tests](tests/) · [License](LICENSE)

## Interactive local demo

Open [demo/index.html](demo/index.html) in your browser. Edit the supplied measured counts or rankings and compute results offline.

![Actual browser demo](assets/browser.png)

## Why

Measure top-k retention and rank-biased overlap (finite extrapolated version), plus Kendall tau on shared IDs (explicitly conditional on intersection). Show losses at each prefix, not only the final overlap.

## Quick start

Python 3.11+, no runtime dependencies, GPU, API keys, or network calls.

```bash
python -m pip install .
rankperturbatlas examples/clean.json
rankperturbatlas examples/flagged.json --json
```

Or run without installing: `python rankperturbatlas.py examples/clean.json`.

## Input contract

before/after arrays of unique nonempty IDs (1–2000 each), k positive bounded by both lengths, persistence in (0,1), min_overlap [0,1]. See [clean](examples/clean.json) and [flagged](examples/flagged.json).
The analysis API returns a JSON-serializable report with `schema_version`, `ok`, `summary`, and `details`.

```python
import json
from pathlib import Path
from rankperturbatlas import analyze

path = Path("examples/clean.json")
result = analyze(json.loads(path.read_text(encoding="utf-8")), path.parent)
print(result["summary"])
```

## Real outputs (synthetic inputs)

### Clean fixture

```text
k: 4
retention: 1.0
rbo: 0.973
shared_kendall_tau: 0.6666666666666667
exit: 0
```
### Flagged fixture

```text
k: 4
retention: 0.5
rbo: 0.4365
shared_kendall_tau: -1.0
exit: 1
```


Exit codes: **0** means policy passed, **1** means valid input flagged a policy failure, **2** means invalid input.
Use `--json` for automation; reports are also committed in `examples/`.

## Limits

Stability is not relevance. RBO is equal-depth top-k extrapolation. Kendall is null for fewer than two common documents; missing items are captured by retention/RBO instead.

## Development

```bash
python -m unittest discover -s tests -v
python -m pip install build
python -m build
```

The workflow tests Linux, Windows, and macOS after installing a built wheel. See [CONTRIBUTING](CONTRIBUTING.md).
No remote services or physical devices are required. Licensed 0BSD.

## References

RBO is the established measure from [Webber, Moffat and Zobel (2010)](https://www.codalism.com/research/papers/wmz10_tois.pdf). This tool uses the equal-depth finite extrapolation and explicitly conditions rank correlation on retained documents.
