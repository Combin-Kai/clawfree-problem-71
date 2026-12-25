# Problem 7.1 · Tableaux and tunnel hook coverings

[English note (PDF)](problem71_en.pdf) · [LaTeX](problem71_en.tex) · [中文证明 (PDF)](problem71_zh.pdf) · [中文 LaTeX](problem71_zh.tex)

This independent research draft examines [Bayer, Castellano and Celano, *Some positive Schur coefficients of claw-free graphs*, arXiv:2612.27462v1](https://arxiv.org/abs/2612.27462v1). All page, theorem and definition references to that paper use the version submitted on 16 December 2026. The proposed modifications are our own. The note has not been peer reviewed. Generative AI assisted with mathematical exploration, writing and verification code.

## The six-vertex example

Keep the numerical labels of the graph with edges $14,35,56$ on $[6]$. Orient the comparable pairs according to the linear extension $(2,1,4,3,5,6)$. For shape $(2,2,1,1)$ the three counts are as follows.

| Object | Count |
| --- | ---: |
| Schur coefficient and number of $P$-tableaux | 20 |
| Identity coverings selected by Theorem 1.1 in v1 | 21 |
| Coverings selected by the proposed all-sinks rule | 20 |

The switch in Definition 6.14 takes `52|634|-|1` to `52|64|3|1`. The final two letters now have equal rank 2 and decreasing labels. This invalidates closure in Theorem 6.18, p. 25. The distinct word `52|64|1|3` is the excess survivor under the original prefix rule. Here `-` denotes an empty hook.

[Inspect all 56 remaining signed rows](signed_words.csv) · [Compare the two original lists](six_vertices.txt)

## Results and scope

- The corrected count uses every sink after removing the first block. A signed cancellation proves nonnegativity of $[s_{(a,b,1^k)}]X_G$ for every claw-free graph.
- When labels form a linear extension, a direct bijection answers Problem 7.1. It changes at most one member of the second row and preserves the edge orientation.
- For arbitrary fixed labels the original sets can have different cardinalities. The note gives a bijection to the corrected set and characterizes when the original sets have equal size for all labellings, for a fixed shape or a fixed graph.
- A separate argument addresses the descent sets in footnote 3 on p. 29.

## Reproduce the calculations

Use Python 3.10 or later with the standard library and assertions enabled. Run from the repository root. The first two scripts check the original rules without importing the proposed correction. The signed audit uses the direct subsequence routine from the six-vertex script and regenerates the CSV.

| Command | What it checks | Recorded output |
| --- | --- | --- |
| `python3 six_vertices.py` | All 720 words for the two original sets | [Lists](six_vertices.txt) |
| `python3 signed_audit.py` | All 8 geometric tilings, 720 words each, signs and cancellation | [Totals](signed_audit.txt) |
| `python3 problem71.py` | Two six-vertex graphs, a seven-vertex path, the direct map and inverse | [Examples](examples.txt) |
| `python3 enumerate71.py 6 4` | All natural orders through 6, all eligible shapes, both compositions | [Counts](natural_counts.txt) |
| `python3 extra_checks.py` | Descent sets and reversed-label transport through 5 | [Checks](extra_checks.txt) |

The arguments in the notes establish the general statements. The finite tests are cross-checks. The two numerical arguments of `enumerate71.py` are the largest order and the worker count. For a quick check use `5 1`.

The CSV stores the group, permutation in one-line notation, sign, hook blocks, ranks in reading order, odd endpoint word, independent prefix set and selected vertex. Empty endpoint words have a blank field. The group C contains 17 positive and 18 negative terms. The remaining 21 rows have positive sign.

### Run a direct example

```python
from problem71 import adj, pairs, forward, backward, cover

g = adj(6, pairs(range(1, 7)))
w = (1, 3, 2, 4, 6, 5)
z = forward(g, 2, 2, w)
assert z == (3, 1, 4, 6, 2, 5)
assert backward(g, 2, 2, z) == w

h = adj(6, [(1, 4), (3, 5), (5, 6)])
assert cover(h, 2, 2, (5, 2, 6, 4, 1, 3)) == 1
```

Tableau rows are read left to right. Horizontal tunnel hooks are read right to left. Both readings move down the diagram. The values of `cover` are 0 for rejection, 1 for original acceptance only, and 2 for both rules. Use `bridge` with a linear extension for arbitrary labels. Its inverse expects a corrected covering. Use `descent_map` for the separate descent bijection.

## Build the notes

Each source is self-contained. Run XeLaTeX twice on each file to resolve the references.

```sh
xelatex problem71_en.tex
xelatex problem71_en.tex
xelatex problem71_zh.tex
xelatex problem71_zh.tex
```

The Chinese note uses Noto Serif CJK SC, Noto Sans CJK SC and DejaVu Sans Mono.

## 中文导读

本文讨论预印本 v1 中的计数公式。中文稿第 6 节展示反例，解释同秩顶点重新排列后怎样产生新的下降，并逐项复算符号和。第 1 至 4 节给出自然标号下的直接双射，第 5 节给出任意标号的修正规则及一般无爪图上的非负性证明。第 7 节讨论最小反例和两个分类定理，第 8 节处理原文第 29 页脚注 3 的下降集问题。中英文稿的章节顺序有所不同。

本项目为独立研究草稿，使用了生成式人工智能辅助推导、写作和程序检验，尚未经同行评审。这里只链接原始预印本，仓库中提供的修正由本项目提出。
