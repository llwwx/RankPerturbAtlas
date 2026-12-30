<div align="center">

[English](README.md) · **简体中文** · [持续集成](https://github.com/llwwx/RankPerturbAtlas/actions/workflows/ci.yml)

<img src="assets/banner.zh-CN.svg" alt="RankPerturbAtlas · 前四名没换人，第一名却变了" width="100%">

**在多个深度对比排序列表，查出前 k 项集合没变但首位结果已换人的情况。**

[交互演示](#交互演示) · [快速开始](#快速开始) · [集成示例](#集成示例) · [输入与输出](#输入与输出) · [命令行参考](#命令行参考) · [开发验证](#开发验证)

</div>

## 一分钟试跑

交换 `a` 和 `b` 后，前四名保留率仍为 1，但只显示首条答案的产品会呈现不同内容。示例要求前 1 名和前 2 名均完全重合。

在仓库根目录用 Python 3.11 或更高版本运行

```bash
python rankperturbatlas.py examples/cutoffs.json --json
```

[输入](examples/cutoffs.json) → [完整报告](examples/cutoffs.report.json)，`REVIEW`，退出码 `1`。

<img src="assets/concept.zh-CN.svg" alt="前两名交换位置。深度为 1 时没有共同项，深度从 2 到 4 的重合率都为 100%。" width="100%">

> 即使前四名完全重合，也要检查首位门槛。在交互示例中调整深度，观察重合率从哪一层恢复。

<details>
<summary>查看 JSON 示例</summary>

报告中的 `summary`

```json
{"k":4,"retention":1.0,"rbo":0.9,"shared_kendall_tau":0.6666666666666667,"failed_cutoffs":1}
```

</details>

## 如何读懂各深度检查

在非空数组 `cutoffs` 中，每项指定 1 到 `k` 的唯一整数 `depth` 和 0 到 1 的 `min_overlap`。重合率为两个前缀中共同 ID 数除以深度。示例中深度 1 得 0，深度 2 得 1。图中的环标记下限，橙色表示未达标。

所有深度及原有 top-k 的 `min_overlap` 均达标才通过，等于下限也算通过。`details.cutoffs` 按深度排序。如需检查共同文档内部的次序变化，可另看 Kendall 指标。结果仅反映稳定性，不能判断检索相关性。

## 交互演示

在本地打开 [demo/index.html](demo/index.html)，点击右上角的 **简体中文**。页面默认载入 **分层门槛** 样例。

把深度滑块从 1 调到 2。两边都包含 a 和 b 后，重合率从 0% 升至 100%。

<img src="assets/browser.png" alt="逐层对照新旧排名，检查每个深度保留了多少结果。" width="100%">

[观看中文演示](assets/walkthrough.zh-CN.mp4) · 13.5 秒，无声，中文字幕。

## 为什么用 RankPerturbAtlas

- 首位结果变化。
- 共同文档顺序反转。
- 结果集合丢失条目。

## 工作原理

沿每个前缀计算重合率，显示文档流失发生的深度。报告同时给出前 `k` 名的保留率、有限深度外推 RBO，以及共同 ID 在两个列表中的 Kendall 秩相关系数。

## 快速开始

也可以打开 [demo/index.html](demo/index.html)，切换到中文后任选三组样例之一，或编辑 JSON 并点击 **重新分析**。

在仓库根目录使用 **Python 3.11 或更高版本** 即可运行，只需标准库。

```bash
python rankperturbatlas.py examples/clean.json
python -m pip install .
rankperturbatlas examples/clean.json --json
```

下一条命令预期返回退出码 1。查看报告即可定位触发复核的原因。

```bash
rankperturbatlas examples/flagged.json
```

<img src="assets/demo.zh-CN.svg" alt="RankPerturbAtlas 终端实录，clean.json 退出码 0，flagged.json 退出码 1" width="100%">

## 集成示例

### 只改一处，验证判定边界

在内存中修改通过检查的样例，观察判定如何改变。原文件保持不变。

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

预期摘要

```json
{
  "k": 4,
  "retention": 0.5,
  "rbo": 0.3645,
  "shared_kendall_tau": -1.0
}
```

### 持续集成检查

安装后可在流水线中运行通过样例并保存 JSON 报告。将输入路径换成自己的文件即可执行相同检查。

```bash
rankperturbatlas examples/clean.json --json > report.json
```

## 输入与输出

`before` 和 `after` 各含 1 到 2,000 个不重复的非空文档 ID。`k` 是正整数，不超过任一列表长度。`persistence` 严格介于 0 和 1 之间，`min_overlap` 可取 0 到 1 之间的值，包含两个端点。

下表列出 [clean.json](examples/clean.json) 和 [flagged.json](examples/flagged.json) 的字段。括号内为集合大小，横线表示该样例未提供此字段。

| 输入字段 | clean | flagged |
| --- | --- | --- |
| `before` | 数组 (4) | 数组 (4) |
| `after` | 数组 (4) | 数组 (4) |
| `k` | `4` | `4` |
| `persistence` | `0.9` | `0.9` |
| `min_overlap` | `0.75` | `0.75` |

报告包含版本 `schema_version`、布尔判定 `ok`、摘要 `summary` 和明细 `details`。以下为两份样例的实测摘要。

| 摘要字段 | clean | flagged |
| --- | --- | --- |
| `k` | `4` | `4` |
| `retention` | `1.0` | `0.5` |
| `rbo` | `0.973` | `0.4365` |
| `shared_kendall_tau` | `0.6666666666666667` | `-1.0` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## 命令行参考

```text
rankperturbatlas [-h] [--version] [--json] input
```

使用 `--json` 输出结构化报告，`--version` 查看版本，`-h` 显示帮助。

| 退出码 | 含义 |
| ---: | --- |
| 0 | 输入通过了所配置的检查。 |
| 1 | 输入有效，检查结果需要复核。请查看 `details`。 |
| 2 | 命令或输入有误。请查看标准错误流后再试。 |

## 适用范围与限制

排序稳定性不能衡量检索相关性。前 `k` 名中共同文档少于两个时，`shared_kendall_tau` 为 `null`。缺失文档的影响由保留率和 RBO 反映。

## 参考文献

排名偏置重叠度（RBO）由 [Webber、Moffat 和 Zobel（2010）](https://www.codalism.com/research/papers/wmz10_tois.pdf) 提出。本工具对两个等长的前 `k` 名列表使用有限深度外推公式，只在共同文档上计算 Kendall 秩相关系数。

## 开发验证

<img src="assets/badges.zh-CN.svg" alt="Python 3.11+，仅用标准库，版本 0.1.0，0BSD" width="490">

仓库的[工作流](.github/workflows/ci.yml)覆盖 Linux、Windows、macOS 和 Python 3.11、3.12。可在干净的环境中从仓库根目录用 Bash 复核。

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[测试](tests/) · [贡献指南](CONTRIBUTING.md) · [更新记录](CHANGELOG.md)

## 许可证

[Zero-Clause BSD (0BSD)](LICENSE)
