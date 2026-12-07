#!/usr/bin/env python3
"""Build Option B slides.pptx for AIE1901 final project."""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent
FIG = ROOT / "figures"
OUT = ROOT / "slides.pptx"


def _set_run(run, size=18, bold=False, color=(20, 40, 70)):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = RGBColor(*color)
    run.font.name = "Calibri"


def add_title(slide, text, top=0.3, size=28):
    box = slide.shapes.add_textbox(Inches(0.5), Inches(top), Inches(9), Inches(0.7))
    tf = box.text_frame
    tf.clear()
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = text
    _set_run(run, size=size, bold=True, color=(31, 78, 121))


def add_bullets(slide, lines, left=0.6, top=1.2, width=8.8, height=5.5, size=16):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    tf.clear()
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.level = 1 if line.startswith("  ") else 0
        text = line[2:] if line.startswith("  ") else line
        run = p.add_run()
        run.text = text
        _set_run(run, size=size)
        p.space_after = Pt(7)


def add_footer(slide, page: str):
    box = slide.shapes.add_textbox(Inches(0.5), Inches(7.0), Inches(9), Inches(0.3))
    p = box.text_frame.paragraphs[0]
    run = p.add_run()
    run.text = f"AIE1901 Final · Option B · SummitSim Multilingual Conference · {page}"
    _set_run(run, size=11, color=(110, 110, 110))


def maybe_picture(slide, path: Path, left, top, width):
    if path.exists():
        slide.shapes.add_picture(str(path), Inches(left), Inches(top), width=Inches(width))


def main():
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    s = prs.slides.add_slide(blank)
    add_title(s, "SummitSim: Multilingual LLM Conference", top=1.8, size=30)
    box = s.shapes.add_textbox(Inches(0.5), Inches(2.8), Inches(9), Inches(3.2))
    tf = box.text_frame
    for i, line in enumerate([
        "AIE1901: Large Language Models for Social Simulations",
        "CUHK Shenzhen · School of Artificial Intelligence",
        "",
        "Student: Qiushi Zhang  |  Student ID: [FILL IN]",
        "Option B: From-scratch LLM social simulation + visualizations",
        "Scenario: 10 delegates (5M/5F) from CN · KR · JP · UK · US",
        "Group: Individual / Group [X]  |  Teammates: [FILL IN]",
    ]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        run = p.add_run()
        run.text = line
        _set_run(run, size=16, color=(50, 50, 50))
    add_footer(s, "1/8")

    s = prs.slides.add_slide(blank)
    add_title(s, "1. Overview")
    add_bullets(s, [
        "Objective: simulate cross-cultural deliberation with multilingual LLM agents.",
        "Scenario: Global AI Governance Summit with 5 agenda rounds.",
        "Cast: one man + one woman from China, Korea, Japan, UK, USA (10 total).",
        "Each delegate is multilingual (native + English + a regional language).",
        "Research question: do language policy and memory change consensus?",
        "We compare English-only vs free multilingual vs facilitated mediation,",
        "  and ablate memory window size (0 / 3 / 10).",
    ])
    add_footer(s, "2/8")

    s = prs.slides.add_slide(blank)
    add_title(s, "2. System Design & Methodology")
    add_bullets(s, [
        "Architecture: profiles → agenda loop → language choice → LLM JSON turn → metrics",
        "Agent state: stance ∈ [−1, +1] (globalist ↔ nationalist AI governance)",
        "Prompt includes persona, cultural values, public floor, private memory",
        "Output contract: utterance, language_used, stance_delta, council vote, allies",
        "Language policies:",
        "  english_only — lingua franca forced",
        "  multilingual — prefer shared native/partner language when possible",
        "  facilitated — mediator (Yuki Sato) speaks early to bridge positions",
        "Backend: local reproducible policy (default) or optional OpenAI API",
    ], size=15)
    maybe_picture(s, FIG / "architecture.png", 5.6, 4.2, 4.0)
    add_footer(s, "3/8")

    s = prs.slides.add_slide(blank)
    add_title(s, "2b. Delegates & Agenda")
    add_bullets(s, [
        "CN: Wei Chen / Li Na · KR: Min-jun Park / Soo-yeon Kim",
        "JP: Hiro Tanaka / Yuki Sato · UK: James Wilson / Emily Brown",
        "US: Michael Johnson / Sophia Martinez",
        "Agenda rounds:",
        "  1) Global standards vs national control",
        "  2) Data sovereignty & cross-border research",
        "  3) Cultural values in AI alignment",
        "  4) Multilingual education & youth access",
        "  5) Closing vote on a joint multilingual governance council",
    ], size=15)
    add_footer(s, "4/8")

    s = prs.slides.add_slide(blank)
    add_title(s, "3. Experiments & Results — variants")
    add_bullets(s, [
        "Facilitated reaches highest consensus (0.75); mem10 reaches 0.80.",
        "English-only collapses language diversity to 1 but consensus is only mid-tier.",
        "Multilingual keeps 4 languages in play and improves agreement vs no-memory.",
    ], top=1.0, height=1.6, size=15)
    maybe_picture(s, FIG / "compare_variants.png", 0.6, 2.6, 8.8)
    add_footer(s, "5/8")

    s = prs.slides.add_slide(blank)
    add_title(s, "3b. Language use & stance dynamics")
    maybe_picture(s, FIG / "multilingual_mem3_languages.png", 0.3, 1.1, 4.5)
    maybe_picture(s, FIG / "multilingual_mem3_stances.png", 5.0, 1.1, 4.7)
    add_bullets(s, [
        "Left: multilingual_mem3 language mix (Chinese/Korean/Japanese/English).",
        "Right: stance trajectories over 5 rounds; memory softens extremes.",
    ], top=5.5, height=1.2, size=14)
    add_footer(s, "6/8")

    s = prs.slides.add_slide(blank)
    add_title(s, "4. Insights, Challenges, Reflections")
    add_bullets(s, [
        "Insight: forcing English equalizes access but can flatten cultural signaling.",
        "Insight: allowing native-language turns + shared English raises both diversity and consensus.",
        "Insight: a facilitator / longer memory both push closing votes toward yes/conditional.",
        "Challenge: real multilingual LLMs are costly; we ship a local JSON-compatible backend.",
        "Challenge: evaluating “understanding” across languages needs bilingual human raters.",
        "Limitation: local engine approximates cultural styles; live GPT prose would be richer.",
        "Future: speech TTS per language, private side-chats, and real API A/B tests.",
    ], size=15)
    add_footer(s, "7/8")

    s = prs.slides.add_slide(blank)
    add_title(s, "5. Group Member Contributions")
    add_bullets(s, [
        "If individual:",
        "  Qiushi Zhang — SummitSim design, experiments, slides, video packaging.",
        "If group, replace with real split:",
        "  [Member A, ID] — agent profiles + conference loop",
        "  [Member B, ID] — variants/metrics + plots",
        "  [Member C, ID] — slides/video + README/ZIP",
        "Submission ZIP: AIE1901_Final_GroupX.zip (fill X / IDs before upload).",
        "Run: cd option_b && python3 run_option_b.py",
    ])
    add_footer(s, "8/8")

    prs.save(OUT)
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
