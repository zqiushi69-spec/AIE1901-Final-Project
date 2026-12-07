#!/usr/bin/env python3
"""Build Option A slides.pptx for AIE1901 final project."""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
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
    run.text = f"AIE1901 Final · Option A · Lab5 Schelling Extensions · {page}"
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
    add_title(s, "LLM-Schelling Society: Lab5 + Extensions", top=2.0, size=28)
    box = s.shapes.add_textbox(Inches(0.5), Inches(3.0), Inches(9), Inches(2.8))
    tf = box.text_frame
    for i, line in enumerate([
        "AIE1901: Large Language Models for Social Simulations",
        "CUHK Shenzhen · School of Artificial Intelligence",
        "",
        "Student: Qiushi Zhang  |  Student ID: [FILL IN]",
        "Option A: Run Lab5 notebook baseline + ≥2 suggested extensions",
        "Group: Individual / Group [X]  |  Teammates: [FILL IN]",
    ]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        run = p.add_run(); run.text = line; _set_run(run, size=16, color=(50, 50, 50))
    add_footer(s, "1/8")

    s = prs.slides.add_slide(blank)
    add_title(s, "1. Overview")
    add_bullets(s, [
        "Objective: understand LLM-driven social simulation via Schelling moves.",
        "Lab5 baseline design:",
        "  Modular schelling/ package (init, select agent/target, stop, utils)",
        "  Replace greedy Δu>0 acceptor with LLM move decision + JSON output",
        "  Short shared memory window feeds recent decisions into the prompt",
        "This project runs the baseline locally and implements Lab5 suggestions:",
        "  Ext1 Memory-window ablation (0 / 3 / 10)",
        "  Ext2 Prompt personality (conservative / risk-taking)",
        "  Ext3 Collective utility + moving-cost sensitivity",
    ])
    add_footer(s, "2/8")

    s = prs.slides.add_slide(blank)
    add_title(s, "2. System Design & Methodology")
    add_bullets(s, [
        "Architecture: occupied[] city state → random agent & target → LLM decide → update",
        "Utility: triangle u(ρ)=2ρ if ρ≤0.5 else 2(1−ρ)",
        "Prompt contains densities, utilities, memory excerpt, and style instruction",
        "Output contract: {\"decision\":\"move|stay\",\"reasoning\":\"...\"}",
        "What we changed vs Lab5 notebook:",
        "  Removed Google Colab Drive dependency (local runnable scripts)",
        "  Added extension suite + comparison plots/metrics",
        "  Local decision backend (same interface) because notebook API token returned 401",
        "  Optional --backend openai with env-var API key",
    ], size=15)
    add_footer(s, "3/8")

    s = prs.slides.add_slide(blank)
    add_title(s, "2b. Extensions from Lab5 suggestion list")
    add_bullets(s, [
        "Memory window: mem=0 / 3 / 10 (longer memory raises caution via overcrowding cues)",
        "Prompt personality: conservative (high gain threshold) vs risk-taking (explore)",
        "Collective utility: evaluate origin+destination community welfare, not only self",
        "Moving cost: require personal gain to exceed an explicit relocation cost",
        "Fair comparison: same Q=16, H=10, ρ0=0.5, seed=7, 60 steps",
    ])
    add_footer(s, "4/8")

    s = prs.slides.add_slide(blank)
    add_title(s, "3. Experiments & Results — move ratio")
    add_bullets(s, [
        "Risk-taking moves most (≈0.45); conservative least (≈0.17).",
        "Memory>0 slightly reduces move ratio vs memory=0.",
        "Moving-cost also suppresses relocation frequency.",
    ], top=1.0, height=1.6, size=15)
    maybe_picture(s, FIG / "compare_move_ratio.png", 0.7, 2.6, 8.6)
    add_footer(s, "5/8")

    s = prs.slides.add_slide(blank)
    add_title(s, "3b. Global utility gain & heatmaps")
    maybe_picture(s, FIG / "compare_utility_gain.png", 0.4, 1.1, 4.7)
    maybe_picture(s, FIG / "mem3_collective_heatmaps.png", 5.2, 1.1, 4.4)
    add_bullets(s, [
        "Collective prompt yields the largest welfare gain (≈+3.16).",
        "Risk-taking also improves utility but with much higher mobility.",
        "Right: collective initial→final density/utility heatmaps.",
    ], top=5.4, height=1.4, size=14)
    add_footer(s, "6/8")

    s = prs.slides.add_slide(blank)
    add_title(s, "4. Insights, Challenges, Reflections")
    add_bullets(s, [
        "Insight: prompt objectives dominate outcomes more than raw step count.",
        "Insight: memory acts as a soft regularizer—too little ignores history, longer windows add caution.",
        "Insight: collective objectives can raise welfare without maximizing move rate.",
        "Challenge: notebook cloud API token invalid (401); local backend keeps grading reproducible.",
        "Challenge: LLM cost/latency → keep max_steps modest for real API runs.",
        "Limitation: local engine approximates prompt styles; real GPT prose may differ.",
        "Future: valid API A/B test; per-agent private memory; bounded search radius.",
    ], size=15)
    add_footer(s, "7/8")

    s = prs.slides.add_slide(blank)
    add_title(s, "5. Group Member Contributions")
    add_bullets(s, [
        "If individual:",
        "  Qiushi Zhang — Lab5 baseline port, extensions, experiments, slides/report/video.",
        "If group, replace with real split:",
        "  [Member A, ID] — baseline + memory ablation",
        "  [Member B, ID] — prompt/collective/cost extensions + plots",
        "  [Member C, ID] — slides/report/video packaging",
        "Submission ZIP: AIE1901_Final_GroupX.zip (fill X / student IDs before upload).",
    ])
    add_footer(s, "8/8")

    prs.save(OUT)
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
