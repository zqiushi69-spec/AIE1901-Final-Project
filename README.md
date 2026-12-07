# AIE1901 Final Project (Option A)

**Course:** Large Language Models for Social Simulations  
**School:** School of Artificial Intelligence, CUHK Shenzhen  
**Student:** Qiushi Zhang  
**Option:** A — Lab5 Schelling LLM simulation + extensions

## What's inside

- `slides.pptx` — presentation
- `report.pdf` — written report (same structure as slides)
- `video.mp4` — ≤3 min narrated summary
- `README.txt` — run instructions for graders
- `option_a/` — runnable baseline + extensions
- `lab5/` — original Lab5 notebook and `schelling/` package
- `AIE1901_Final_GroupX.zip` — submission package (rename GroupX before upload)
- `figures/` — selected plots

## Quick start

```bash
cd option_a
pip install numpy matplotlib
python3 run_lab5_baseline.py
python3 run_option_a.py --backend local --max-steps 60 --seed 7
```

Optional real LLM:

```bash
export OPENAI_API_KEY=...
export OPENAI_BASE_URL=https://api.shubiaobiao.cn/v1/
export OPENAI_MODEL=gpt-4o-mini
python3 run_option_a.py --backend openai --max-steps 20 --seed 7
```

## Extensions implemented

1. Memory-window ablation (`0 / 3 / 10`)
2. Prompt personality (`conservative` / `risk_taking`)
3. Collective utility + moving-cost prompts

## Note

The API token embedded in the original Lab5 notebook returned HTTP 401 in our test environment. Delivered experiments use a local decision backend with the same prompt/JSON interface for reproducibility.

## Generative Agents video

The submission `video.mp4` is a ≤3-minute narrated summary of
**Generative Agents: Interactive Simulacra of Human Behavior** (Park et al., 2023):
memory stream, retrieval (recency/importance/relevance), reflection, planning,
Smallville sandbox, and emergent social behavior — connected to AIE1901.
Regenerate with: `python3 build_generative_agents_video.py`

