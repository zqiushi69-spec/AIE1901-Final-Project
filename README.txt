AIE1901 Final Project — Option A (Lab5 Schelling + Extensions)
==============================================================
Course: Large Language Models for Social Simulations
School of Artificial Intelligence, CUHK Shenzhen
Student: Qiushi Zhang
Student ID: [FILL IN]
Group: Individual / Group [X]
Option: A (Lab5 notebook + ≥2 suggested extensions)

Project summary
---------------
Baseline: Lab5 “Build Your Own LLM Society” Schelling simulation
(modular schelling/ package + LLM move decision + short memory).

Implemented extensions from the Lab5 suggestion list:
  1) Memory-window ablation (0 / 3 / 10)
  2) Prompt personality (baseline / conservative / risk-taking)
  3) Extra suggestions also implemented: collective utility + moving cost

How to run
----------
cd option_a
pip install numpy matplotlib
# optional for real LLM: pip install openai

# Lab5-style baseline (20 steps)
python3 run_lab5_baseline.py

# Full extension suite (recommended)
python3 run_option_a.py --backend local --max-steps 60 --seed 7

# Real LLM (requires valid key)
export OPENAI_API_KEY=...          # or SHUBIAOBIAO_API_KEY
export OPENAI_BASE_URL=https://api.shubiaobiao.cn/v1/
export OPENAI_MODEL=gpt-4o-mini
python3 run_option_a.py --backend openai --max-steps 20 --seed 7

Note on backend
---------------
The API token embedded in the original Lab5 notebook returned HTTP 401
(Invalid token) in this environment. Delivered experiments therefore use a
local decision engine with the SAME prompt-style interface/JSON contract so
the pipeline is fully reproducible. Swap in a valid key with --backend openai.

ZIP contents
------------
  slides.pptx
  report.pdf
  video.mp4                 (≤3 minutes summary)
  README.txt
  option_a/                 runnable Option A code + data + figures
  lab5/                     original Lab5 notebook + schelling package
  figures/                  selected figures copied for slides/report
  code/                     earlier Option B demo (optional extra; not required)

Placeholders to fill before upload
----------------------------------
  Student ID, GroupX number, teammate contribution split (if any)
  Rename ZIP to AIE1901_Final_GroupX.zip
