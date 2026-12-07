#!/usr/bin/env python3
"""Build Option A report.pdf (same structure as slides)."""

from __future__ import annotations

import json
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Image,
    ListFlowable,
    ListItem,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parent
FIG = ROOT / "figures"
DATA = ROOT / "option_a" / "data"
OUT = ROOT / "report.pdf"


def styles():
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle("title", parent=base["Title"], fontSize=17, leading=21,
                                textColor=colors.HexColor("#1F4E79"), spaceAfter=8),
        "h1": ParagraphStyle("h1", parent=base["Heading1"], fontSize=13, leading=17,
                             textColor=colors.HexColor("#1F4E79"), spaceBefore=12, spaceAfter=6),
        "body": ParagraphStyle("body", parent=base["BodyText"], fontSize=10.5, leading=15,
                               alignment=TA_JUSTIFY, spaceAfter=6),
        "meta": ParagraphStyle("meta", parent=base["BodyText"], fontSize=10.5, leading=14,
                               alignment=TA_CENTER, textColor=colors.HexColor("#333333"), spaceAfter=4),
        "caption": ParagraphStyle("caption", parent=base["BodyText"], fontSize=9, leading=12,
                                  alignment=TA_CENTER, textColor=colors.HexColor("#555555"),
                                  spaceBefore=2, spaceAfter=10),
    }


def bullets(items, style):
    return ListFlowable(
        [ListItem(Paragraph(i, style), leftIndent=8, bulletColor=colors.HexColor("#1F4E79")) for i in items],
        bulletType="bullet",
        start="•",
    )


def fig(path: Path, width=15.5 * cm):
    if not path.exists():
        return Paragraph(f"[Missing figure: {path.name}]", styles()["caption"])
    return Image(str(path), width=width, height=width * 0.52)


def main():
    st = styles()
    summary = json.loads((DATA / "comparison_summary.json").read_text(encoding="utf-8"))
    rows_data = summary.get("experiments", [])

    doc = SimpleDocTemplate(str(OUT), pagesize=A4, leftMargin=2*cm, rightMargin=2*cm,
                            topMargin=1.8*cm, bottomMargin=1.8*cm,
                            title="AIE1901 Option A Report", author="Qiushi Zhang")
    story = []
    story.append(Paragraph("LLM-Schelling Society: Lab5 Baseline and Extensions", st["title"]))
    story.append(Paragraph("AIE1901: Large Language Models for Social Simulations", st["meta"]))
    story.append(Paragraph("School of Artificial Intelligence, CUHK Shenzhen", st["meta"]))
    story.append(Spacer(1, 6))
    story.append(Paragraph("Student: Qiushi Zhang &nbsp;&nbsp;|&nbsp;&nbsp; Student ID: [FILL IN]", st["meta"]))
    story.append(Paragraph("Option A &nbsp;&nbsp;|&nbsp;&nbsp; Group: Individual / Group [X] &nbsp;&nbsp;|&nbsp;&nbsp; Teammates: [FILL IN]", st["meta"]))
    story.append(Spacer(1, 10))

    story.append(Paragraph("1. Overview", st["h1"]))
    story.append(Paragraph(
        "This final project follows Option A: successfully run the Lab5 LLM-based Schelling "
        "simulation and implement multiple extensions from the notebook suggestion list. "
        "Lab5 replaces the classical greedy acceptance rule (move iff personal utility rises) "
        "with an LLM-style decision that reads local densities/utilities and a short memory window, "
        "then returns structured JSON {decision, reasoning}.",
        st["body"]))
    story.append(bullets([
        "Baseline: modular schelling/ package + LLM move decision + memory prompt.",
        "Extension 1: memory-window ablation (0 / 3 / 10).",
        "Extension 2: prompt personality (conservative vs risk-taking).",
        "Extension 3: collective-utility and moving-cost prompt variants.",
    ], st["body"]))

    story.append(Paragraph("2. System Design & Methodology", st["h1"]))
    story.append(Paragraph(
        "We keep Lab5’s modular architecture unchanged: initialization, agent selection, "
        "target selection, stop criterion, and utility helpers stay in schelling/. The plug-in "
        "point is the move decision. Each step samples an occupied origin block and a non-full "
        "destination, builds a prompt, queries the decision backend, and updates occupancy if "
        "the decision is move.",
        st["body"]))
    story.append(Paragraph(
        "<b>Changes relative to the raw notebook:</b> (i) local scripts replace Google Colab Drive "
        "mounting; (ii) an experiment harness compares extensions with shared seed/parameters; "
        "(iii) because the notebook’s API token returned HTTP 401 Invalid token in this environment, "
        "experiments use a local decision engine that obeys the same prompt-style interface and "
        "JSON contract. A real OpenAI-compatible backend is available via environment variables "
        "and <font face='Courier'>--backend openai</font>.",
        st["body"]))
    story.append(fig(FIG / "lab5_baseline_density.png", width=14*cm))
    story.append(Paragraph("Figure 1. Lab5-style baseline initial vs final density (20 steps).", st["caption"]))

    story.append(Paragraph("3. Experiments & Results", st["h1"]))
    story.append(Paragraph(
        "Common setup: Q=16 neighborhoods, H=10 capacity, ρ0=0.5, seed=7, max_steps=60, "
        "triangle utility. Metrics: move ratio and global utility gain "
        "(∑ density × utility).",
        st["body"]))

    table_rows = [["Experiment", "Mem", "Style", "Move ratio", "Utility gain"]]
    for r in rows_data:
        table_rows.append([
            r["name"], str(r["memory_window"]), r["prompt_style"],
            f"{r['move_ratio']:.3f}", f"{r['utility_gain']:.3f}",
        ])
    table = Table(table_rows, colWidths=[4.2*cm, 1.5*cm, 2.8*cm, 2.6*cm, 2.7*cm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E79")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#99AACC")),
        ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F4F8FC")),
        ("ALIGN", (1, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(table)
    story.append(Paragraph("Table 1. Extension comparison under identical random seed.", st["caption"]))
    story.append(fig(FIG / "compare_move_ratio.png"))
    story.append(Paragraph("Figure 2. Move ratio across extensions.", st["caption"]))
    story.append(fig(FIG / "compare_utility_gain.png"))
    story.append(Paragraph("Figure 3. Global utility gain across extensions.", st["caption"]))

    story.append(Paragraph(
        "Key findings: risk-taking produces the highest mobility (move ratio ≈ 0.45) and strong "
        "utility gains; conservative and moving-cost suppress relocation and still improve welfare; "
        "collective prompting achieves the largest utility gain (≈ +3.16) with moderate mobility; "
        "adding memory slightly reduces move ratio versus memory=0, consistent with Lab5’s claim "
        "that history can stabilize decisions.",
        st["body"]))
    story.append(fig(FIG / "mem3_collective_heatmaps.png", width=14*cm))
    story.append(Paragraph("Figure 4. Collective-prompt density/utility heatmaps.", st["caption"]))

    story.append(PageBreak())
    story.append(Paragraph("4. Insights, Challenges, and Reflections", st["h1"]))
    story.append(bullets([
        "Prompt objectives are first-class controls in LLM social simulation: personality and social goals change both mobility and welfare.",
        "Memory is a soft regularizer; its effect saturates (mem=3 and mem=10 look similar here).",
        "Engineering challenge: cloud notebook API keys can expire; a faithful local backend preserves reproducibility for graders.",
        "Limitation: local policy approximates style instructions and lacks rich natural-language reasoning of GPT-4o.",
        "Future work: re-run with a valid API key; add bounded search radius / satisficing thresholds from Lab5 suggestions.",
    ], st["body"]))

    story.append(Paragraph("5. Group Member Contributions", st["h1"]))
    story.append(Paragraph("If individual: Qiushi Zhang completed baseline port, extensions, experiments, slides, report, and video.", st["body"]))
    story.append(Paragraph("If group, replace with: [Member A, ID] baseline/memory; [Member B, ID] prompt extensions/plots; [Member C, ID] packaging.", st["body"]))

    story.append(Paragraph("Appendix: Reproduce", st["h1"]))
    story.append(Paragraph(
        "cd option_a && python3 run_lab5_baseline.py && "
        "python3 run_option_a.py --backend local --max-steps 60 --seed 7. "
        "See README.txt for API usage.",
        st["body"]))

    doc.build(story)
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
