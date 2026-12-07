AIE1901 Final Project — Option B (SummitSim Multilingual Conference)
====================================================================
Course: Large Language Models for Social Simulations
School of Artificial Intelligence, CUHK Shenzhen
Student: Qiushi Zhang
Student ID: [FILL IN]
Group: Individual / Group [X]
Option: B (from-scratch LLM social simulation)

Project summary
---------------
SummitSim simulates a Global AI Governance Summit with 10 delegates:
  - 5 men + 5 women
  - Country pairs: China, Korea, Japan, United Kingdom, United States
  - Each agent is multilingual (native + English + regional language)
  - 5 agenda rounds ending in a vote on a joint multilingual council

Experimental variants:
  1) english_only   — English lingua franca only
  2) multilingual   — prefer shared native/partner languages
  3) facilitated    — mediator speaks early to bridge positions
  4) memory ablation — window sizes 0 / 3 / 10

How to run
----------
cd option_b
pip install numpy matplotlib
# optional for real LLM: pip install openai

# Full experiment suite (recommended; local reproducible backend)
python3 run_option_b.py --backend local --seed 7

# Real LLM (requires valid key)
export OPENAI_API_KEY=...
# optional:
# export OPENAI_BASE_URL=...
# export OPENAI_MODEL=gpt-4o-mini
python3 run_option_b.py --backend openai --seed 7 --max-rounds 5

Rebuild slides / video (optional)
---------------------------------
python3 build_slides.py
python3 build_video.py

Outputs
-------
option_b/data/*.json              raw experiment results + transcripts
option_b/figures/*.png            plots used in slides/video
slides.pptx                       required slides (5-part structure)
video.mp4                         ≤3 minute project introduction
README.txt                        this file

ZIP contents
------------
  slides.pptx
  video.mp4
  README.txt
  option_b/                 SummitSim source + data + figures
  figures/                  selected figures for slides/video
  build_slides.py / build_video.py
  (optional legacy folders from earlier drafts may also appear)

Placeholders to fill before upload
----------------------------------
  Student ID, GroupX number, teammate contribution split (if any)
  Rename ZIP to AIE1901_Final_GroupX.zip
