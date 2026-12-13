# SummitSim Presentation Script (≈ 6 minutes)

> For `slides.pptx` (9 slides)  
> Pace: steady, clear academic English. Hints in parentheses are for slide changes / demo cues.

---

## [Slide 1 | Title] ≈ 35 seconds

Good morning/afternoon, professors. My name is Qiushi Zhang. Today I present my AIE1901 final project, **Option B**: a from-scratch multi-agent social simulation called **SummitSim**.

The scenario is a **Global AI Governance Summit**. There are **ten delegates—five men and five women**—from China, Korea, Japan, the United Kingdom, and the United States. They are multilingual. During the summit they walk, meet, and talk, and finally vote on whether to form a joint multilingual governance council.

---

## [Slide 2 | Overview · Agent Cast] ≈ 55 seconds

The core research question is:  
**When agents bring different cultures and values into the same negotiation setting, how do language policy and interaction style change consensus?**

Each delegate is more than a name. Each one has:
- a native language plus additional languages;
- a role and personality (for example, policy researcher, ethics scholar, founder);
- explicit value labels.

For example, the Chinese side emphasizes harmony and long-term planning; Japan emphasizes safety and quality; Korea emphasizes speed and fairness; the UK emphasizes rule of law and evidence; the US emphasizes innovation, competition, and accountability.

The system tracks two kinds of outcomes:  
**Value clashes**—such as privacy versus collective good, or speed versus safety—and  
**bridges**—such as shared evaluation suites, joint education pledges, or tiered disclosure.

---

## [Slide 3 | Animation: Walking Cultural Dialogue] ≈ 50 seconds  
*(Optionally open the web demo for 15–20 seconds)*

This is our interactive animation. Agents do not only stand and speak. They **walk freely** among the coffee corner, lounge, poster wall, aisle, and round table.

When two delegates approach each other, they start a pairwise dialogue. Speech bubbles mark language and value keywords, and the side log records who walked to whom, what they discussed, and whether it was a clash or a bridge.

In the demo you can see them move while speaking Chinese, Korean, Japanese, or English—so cultural difference becomes visible, not only a number in a table.

> Live demo: https://zqiushi69-spec.github.io/AIE1901-Final-Project/

---

## [Slide 4 | System Design & Methodology] ≈ 55 seconds

The system has two layers.

**Simulation layer:** agent profiles → agenda rounds → language choice → LLM-style decisions → updated stance and votes.  
Each agent has a continuous stance score from more globalist to more nationalist. The prompt includes persona, values, the public floor, and a private memory window. The output is structured JSON: utterance, language used, stance change, and support for the council.

**Visualization layer:** walking, gesturing, facing a partner, bubbles, and connection lines—turning deliberation into observable behavior.

We compare three language policies: English-only, free multilingual exchange, and facilitated mediation. We also ablate memory window size: 0, 3, and 10.

---

## [Slide 5 | Agenda & Hall] ≈ 40 seconds

There are five formal agenda rounds:  
1) global standards versus national control;  
2) data sovereignty and cross-border research;  
3) cultural values in AI alignment;  
4) multilingual education and youth access;  
5) closing vote—whether to support a joint multilingual governance council.

The animated hall and the agenda complement each other: walking chats capture informal negotiation; the table agenda captures formal decision-making. Together they form a complete social simulation.

---

## [Slide 6 | Experimental Results] ≈ 50 seconds

Results show:  
**English-only** collapses language diversity to one language. Communication looks uniform, but cultural signaling weakens, and consensus is not the highest.  
**Multilingual mode** keeps about four languages active and improves consensus.  
**Facilitation** and **longer memory** raise consensus further—showing that hearing prior speech and having a bridge-builder both matter.

In one sentence: language policy is not only convenience; it changes measurable social outcomes.

---

## [Slide 7 | Language Mix, Votes & Trajectories] ≈ 45 seconds

The language chart shows Chinese, Korean, Japanese, and English all appearing under the multilingual setting.  
Closing votes concentrate on **yes** and **conditional**.  
Stance trajectories show that extreme positions soften as dialogue and memory accumulate, and the space for cooperation expands.

This matches the animation: after clash dialogues, agents often propose compromises such as tiered disclosure or “safety gates plus fast experiments.”

---

## [Slide 8 | Insights, Challenges, Reflections] ≈ 50 seconds

Three insights:  
First, walking pairwise chats expose value conflicts before the formal vote.  
Second, China and Japan more often discuss harmony and safety; the UK and US stress liberty and law; Korea balances speed and fairness—these differences are designable and observable.  
Third, multilingual interaction plus light facilitation can improve consensus without erasing cultural voice.

A practical challenge is cost and latency of real multilingual LLMs, so the delivered version uses a reproducible local backend with the same JSON contract, and optionally supports a real API.  
A limitation is that cartoon motion is illustrative; future work includes per-language TTS, private side-chats, and bilingual human evaluation.

---

## [Slide 9 | Contributions & Close] ≈ 30 seconds

I completed this project individually: agent design, conference simulation, walking cultural-dialogue animation, experiments, and packaging of slides and video.

To reproduce: `cd option_b && python3 run_option_b.py`. The animation is on GitHub Pages.

That concludes the SummitSim presentation. Thank you. I welcome your questions.

---

## Timing sheet (≈ 6:00)

| Slide | Content | Suggested time |
|-------|---------|----------------|
| 1 | Title | 0:35 |
| 2 | Overview & values | 0:55 |
| 3 | Animation demo | 0:50 |
| 4 | System design | 0:55 |
| 5 | Agenda | 0:40 |
| 6 | Results | 0:50 |
| 7 | Charts | 0:45 |
| 8 | Insights | 0:50 |
| 9 | Close | 0:30 |
| **Total** |  | **≈ 6:10** |

If over time: shorten the Slide 3 demo to ~10 seconds; on Slide 7 say only that multilingual mode keeps diversity and raises consensus.  
If under time: on Slide 3 show one clash dialogue (privacy vs collective good, or speed vs safety).
