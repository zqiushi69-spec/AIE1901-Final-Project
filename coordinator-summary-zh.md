# AIE1901 期末 — 协调员中文摘要（已切换 Option A）

## 要求回顾
- Option A：跑通 Lab5 + ≥2 个 notebook 建议扩展
- 提交 ZIP：`slides.pptx` + 代码数据 + `README.txt` + (`video.mp4` 或 `report.pdf`)

## 本次交付（Option A）
基于上传的 `Schelling-simulation-Lab5 (1).zip`：

**Baseline**
- 本地可跑 Lab5 Schelling + LLM 决策 + memory（去掉 Colab Drive 依赖）
- `option_a/run_lab5_baseline.py`

**扩展（来自 Lab5 Suggested Explorations，多于 2 个）**
1. Memory window：0 / 3 / 10
2. Prompt personality：conservative / risk_taking
3. Collective utility + moving cost

**实验结果要点（local backend, 60 steps, seed=7）**
- risk_taking 搬家最多（move≈0.45）
- conservative / moving_cost 搬家更少
- collective 全局效用提升最大（≈+3.16）
- memory>0 相对 memory=0 略降搬家率

**重要说明**
- 原 notebook 内 API token 实测 **401 Invalid token**
- 因此实验默认用 **local 决策引擎**（同 prompt/JSON 接口，可复现）
- 可用有效 key：`--backend openai`

## 路径
根目录：`/cursor/stores/bc-8824c43f-4472-4f60-8c57-1df6d03faa51/docs/aie1901-final/`

- `AIE1901_Final_GroupX.zip`
- `slides.pptx` / `report.pdf` / `video.mp4`（约 1分50秒）
- `README.txt`
- `option_a/`（可运行代码+数据+图）
- `lab5/`（原始 notebook + schelling）

## Rubric 自检
| 项 | 状态 |
|----|------|
| Technical Correctness | 已跑通 baseline + 扩展 |
| Creativity & Extension | ≥2 扩展 + 额外 collective/cost |
| Experimental Design | 对比表与多组热图 |
| Presentation | slides/report/video 已按结构更新为 Option A |
| Professionalism | ZIP 完整；待用户填学号/组号 |

用户仍需填：学号、GroupX、若有队友贡献分工。
