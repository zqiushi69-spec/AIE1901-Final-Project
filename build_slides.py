#!/usr/bin/env python3
"""Build a polished Option B slides.pptx with animation character art."""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parent
FIG = ROOT / "figures"
ANIM = FIG / "animation"
OUT = ROOT / "slides.pptx"

NAVY = RGBColor(10, 36, 64)
TEAL = RGBColor(32, 120, 140)
ICE = RGBColor(236, 244, 250)
INK = RGBColor(24, 42, 64)
MUTED = RGBColor(90, 110, 130)
WHITE = RGBColor(255, 255, 255)
GOLD = RGBColor(214, 168, 78)


def _set_run(run, size=16, bold=False, color=INK, name="Calibri"):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = name


def add_bg(slide, prs, top_band=True):
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg.fill.solid()
    bg.fill.fore_color.rgb = ICE
    bg.line.fill.background()
    if top_band:
        band = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(0.18))
        band.fill.solid()
        band.fill.fore_color.rgb = NAVY
        band.line.fill.background()
        accent = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, Inches(0.18), Inches(2.2), Inches(0.08))
        accent.fill.solid()
        accent.fill.fore_color.rgb = TEAL
        accent.line.fill.background()


def add_footer(slide, page: str, prs):
    bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, prs.slide_height - Inches(0.42), prs.slide_width, Inches(0.42)
    )
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()
    box = slide.shapes.add_textbox(Inches(0.4), prs.slide_height - Inches(0.36), Inches(7.5), Inches(0.3))
    p = box.text_frame.paragraphs[0]
    run = p.add_run()
    run.text = "AIE1901 Final · Option B · SummitSim Multilingual Conference"
    _set_run(run, size=11, color=WHITE)
    page_box = slide.shapes.add_textbox(Inches(8.6), prs.slide_height - Inches(0.36), Inches(1.1), Inches(0.3))
    pp = page_box.text_frame.paragraphs[0]
    pp.alignment = PP_ALIGN.RIGHT
    rr = pp.add_run()
    rr.text = page
    _set_run(rr, size=11, color=WHITE)


def title_text(slide, text, top=0.35, size=28, color=NAVY):
    box = slide.shapes.add_textbox(Inches(0.45), Inches(top), Inches(9.1), Inches(0.6))
    tf = box.text_frame
    tf.clear()
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = text
    _set_run(run, size=size, bold=True, color=color)


def bullets(slide, lines, left=0.5, top=1.15, width=9.0, height=4.8, size=16):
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
        _set_run(run, size=size, color=INK)
        p.space_after = Pt(8)


def picture(slide, path: Path, left, top, width):
    if path.exists():
        slide.shapes.add_picture(str(path), Inches(left), Inches(top), width=Inches(width))
        return True
    return False


def card(slide, left, top, width, height):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = WHITE
    shape.line.color.rgb = RGBColor(210, 222, 232)
    shape.adjustments[0] = 0.08
    return shape


def main():
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # 1 Cover
    s = prs.slides.add_slide(blank)
    add_bg(s, prs, top_band=False)
    hero = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(7.5))
    hero.fill.solid()
    hero.fill.fore_color.rgb = NAVY
    hero.line.fill.background()
    picture(s, ANIM / "summit-scene-heroes.jpg", 0, 0, 10)
    # dark overlay panel
    panel = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, Inches(4.55), prs.slide_width, Inches(2.95))
    panel.fill.solid()
    panel.fill.fore_color.rgb = RGBColor(8, 28, 48)
    panel.line.fill.background()
    title_text(s, "SummitSim", top=4.7, size=34, color=WHITE)
    box = s.shapes.add_textbox(Inches(0.5), Inches(5.35), Inches(9), Inches(1.7))
    tf = box.text_frame
    for i, line in enumerate([
        "Multilingual LLM Conference · Animated Social Simulation",
        "AIE1901 · CUHK Shenzhen · Option B",
        "10 delegates · 5M/5F · China · Korea · Japan · UK · USA",
        "Student: Qiushi Zhang  |  Student ID: [FILL IN]",
    ]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        run = p.add_run()
        run.text = line
        _set_run(run, size=15 if i else 17, bold=(i == 0), color=ICE)
    add_footer(s, "1/9", prs)

    # 2 Overview with cast
    s = prs.slides.add_slide(blank)
    add_bg(s, prs)
    title_text(s, "1. Overview · Cast of Animated Agents")
    card(s, 0.4, 1.05, 4.7, 5.4)
    bullets(
        s,
        [
            "Goal: simulate cross-cultural deliberation with visible agents.",
            "Agents freely walk across coffee / lounge / poster / table zones.",
            "They approach partners and exchange pairwise cultural dialogues.",
            "Value clashes: privacy↔collective good, speed↔safety, liberty↔harmony.",
            "Value bridges: shared evals, education pledges, tiered disclosure.",
            "Languages: Chinese / Korean / Japanese / English (+ more).",
            "Also compare English-only · Multilingual · Facilitated policies.",
        ],
        left=0.55,
        top=1.2,
        width=4.4,
        height=5.0,
        size=13,
    )
    picture(s, ANIM / "summit-cast-sheet.jpg", 5.2, 1.15, 4.4)
    add_footer(s, "2/9", prs)

    # 3 Animation showcase
    s = prs.slides.add_slide(blank)
    add_bg(s, prs)
    title_text(s, "1b. Animation · Walk, Meet & Cultural Dialogue")
    live = ANIM / "anim-cultural-walk.png"
    if not live.exists():
        live = ANIM / "anim-live-shot.png"
    picture(s, live, 0.35, 1.0, 9.3)
    add_footer(s, "3/9", prs)

    # 4 System design
    s = prs.slides.add_slide(blank)
    add_bg(s, prs)
    title_text(s, "2. System Design & Methodology")
    card(s, 0.4, 1.05, 5.2, 5.3)
    bullets(
        s,
        [
            "Profiles → agenda loop → language choice → LLM JSON turn",
            "Visual layer: walk / gesture / speech-bubble animation",
            "Stance ∈ [−1,+1] (globalist ↔ nationalist governance)",
            "Prompt: persona, values, public floor, private memory",
            "Output: utterance, language, stance_delta, council vote",
            "Policies:",
            "  english_only — lingua franca",
            "  multilingual — prefer shared native language",
            "  facilitated — mediator speaks early",
            "Backend: local reproducible engine / optional OpenAI",
        ],
        left=0.55,
        top=1.15,
        width=4.9,
        height=5.0,
        size=13,
    )
    picture(s, FIG / "architecture.png", 5.7, 1.2, 3.9)
    picture(s, ANIM / "ppt-active-debate.png", 5.7, 3.7, 3.9)
    add_footer(s, "4/9", prs)

    # 5 Agenda + scene art
    s = prs.slides.add_slide(blank)
    add_bg(s, prs)
    title_text(s, "2b. Summit Agenda & Hall Scene")
    picture(s, ANIM / "summit-scene-heroes.jpg", 0.4, 1.05, 5.4)
    card(s, 5.95, 1.05, 3.65, 5.3)
    bullets(
        s,
        [
            "Round 1: global vs national control",
            "Round 2: data sovereignty",
            "Round 3: cultural values in alignment",
            "Round 4: multilingual youth access",
            "Round 5: closing council vote",
            "",
            "Live demo:",
            "  GitHub Pages animation",
            "  Play → watch agents walk & talk",
        ],
        left=6.1,
        top=1.2,
        width=3.4,
        height=5.0,
        size=13,
    )
    add_footer(s, "5/9", prs)

    # 6 Experiments
    s = prs.slides.add_slide(blank)
    add_bg(s, prs)
    title_text(s, "3. Experiments & Results")
    bullets(
        s,
        [
            "Facilitated / longer memory raise consensus; English-only removes language diversity.",
            "Multilingual keeps 4 languages active while improving agreement vs no-memory.",
        ],
        top=1.0,
        height=1.1,
        size=14,
    )
    picture(s, FIG / "compare_variants.png", 0.5, 2.2, 9.0)
    add_footer(s, "6/9", prs)

    # 7 Language + stance with animation still
    s = prs.slides.add_slide(blank)
    add_bg(s, prs)
    title_text(s, "3b. Language Mix, Votes & Motion Stills")
    picture(s, FIG / "multilingual_mem3_languages.png", 0.35, 1.05, 3.1)
    picture(s, FIG / "multilingual_mem3_votes.png", 3.5, 1.05, 3.1)
    picture(s, ANIM / "ppt-active-debate.png", 6.7, 1.05, 2.95)
    picture(s, FIG / "multilingual_mem3_stances.png", 0.35, 4.05, 9.3)
    add_footer(s, "7/9", prs)

    # 8 Insights
    s = prs.slides.add_slide(blank)
    add_bg(s, prs)
    title_text(s, "4. Insights, Challenges, Reflections")
    card(s, 0.4, 1.1, 9.2, 5.2)
    bullets(
        s,
        [
            "Insight: walking pairwise chats reveal value conflicts before formal votes.",
            "Insight: China/Japan emphasize harmony & safety; US/UK stress liberty & law; Korea balances speed & fairness.",
            "Insight: multilingual turns + facilitation improve consensus without erasing voice.",
            "Challenge: real multilingual LLM cost/latency; local JSON backend keeps grading reproducible.",
            "Challenge: evaluating cross-language understanding needs bilingual raters.",
            "Limitation: cartoon motion is illustrative; richer TTS/avatars are future work.",
            "Future: per-language voice, private side-chats, and live API A/B tests.",
        ],
        left=0.6,
        top=1.25,
        width=8.8,
        height=4.9,
        size=15,
    )
    add_footer(s, "8/9", prs)

    # 9 Contributions
    s = prs.slides.add_slide(blank)
    add_bg(s, prs)
    title_text(s, "5. Group Member Contributions")
    picture(s, ANIM / "ppt-active-walkin.png", 5.5, 1.2, 4.1)
    bullets(
        s,
        [
            "If individual:",
            "  Qiushi Zhang — SummitSim agents, animation, experiments, slides/video.",
            "If group, replace with real split:",
            "  [Member A] — agent profiles + conference loop",
            "  [Member B] — animation + figures",
            "  [Member C] — slides/video + packaging",
            "Run animation: open GitHub Pages or sim-animation/index.html",
            "Run experiments: cd option_b && python3 run_option_b.py",
            "ZIP: AIE1901_Final_GroupX.zip",
        ],
        left=0.5,
        top=1.15,
        width=4.9,
        height=5.2,
        size=14,
    )
    add_footer(s, "9/9", prs)

    prs.save(OUT)
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
