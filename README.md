# AIE1901 Final Project — SummitSim (Option B)

Multilingual LLM social simulation of a **Global AI Governance Summit**.

## Scenario

- **10 delegates**: 5 men + 5 women  
- Country pairs from **China, Korea, Japan, UK, USA**  
- Agents are multilingual and deliberate across 5 agenda rounds  
- Closing vote on a joint multilingual AI governance council  

## Quick start

```bash
cd option_b
pip install numpy matplotlib
python3 run_option_b.py --backend local --seed 7
```

Optional real LLM:

```bash
export OPENAI_API_KEY=...
python3 run_option_b.py --backend openai --seed 7
```

Rebuild deliverables:

```bash
python3 build_slides.py
python3 build_video.py
```

## Deliverables

- `slides.pptx` — required presentation structure  
- `video.mp4` — ≤3 minute introduction  
- `option_b/` — source code, data, figures  
- `README.txt` — run instructions  

## Live character animation (GitHub Pages)

Interactive hall with walking/speaking cartoon delegates:  
https://zqiushi69-spec.github.io/AIE1901-Final-Project/

Locally:

```bash
cd sim-animation
python3 -m http.server 8765
# open http://127.0.0.1:8765/
```
