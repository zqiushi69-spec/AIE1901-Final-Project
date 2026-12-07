#!/usr/bin/env python3
"""Build ≤3 min Option A summary video.mp4."""

from __future__ import annotations

import asyncio
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
FIG = ROOT / "figures"
TMP = ROOT / "_video_build"
OUT = ROOT / "video.mp4"
W, H = 1280, 720
FPS = 30

SCENES = [
    ("01_title", 7, "title", {
        "title": "LLM-Schelling Society",
        "subtitle": "AIE1901 Final Project — Option A",
        "lines": [
            "Lab5 baseline + suggested extensions",
            "CUHK Shenzhen · Qiushi Zhang",
        ],
    }),
    ("02_overview", 13, "bullets", {
        "title": "1. What Option A requires",
        "lines": [
            "Run Lab5 LLM-based Schelling simulation successfully",
            "Implement two or more notebook suggested extensions",
            "We implement memory ablation, personality prompts,",
            "plus collective utility and moving-cost variants",
        ],
    }),
    ("03_design", 14, "bullets", {
        "title": "2. System design",
        "lines": [
            "Keep Lab5 modular schelling package unchanged",
            "Each step: select agent & target, ask LLM-style decision",
            "Prompt includes densities, utilities, and memory",
            "JSON output: move or stay, with one-sentence reason",
        ],
    }),
    ("04_baseline", 12, "figure", {
        "title": "3. Lab5-style baseline run",
        "image": "lab5_baseline_density.png",
        "caption": "Initial vs final density after 20 baseline steps",
    }),
    ("05_moves", 14, "figure", {
        "title": "4. Extension results — move ratio",
        "image": "compare_move_ratio.png",
        "caption": "Risk-taking moves most; conservative / cost move least",
    }),
    ("06_utility", 14, "figure", {
        "title": "5. Extension results — utility gain",
        "image": "compare_utility_gain.png",
        "caption": "Collective prompt achieves the largest welfare gain",
    }),
    ("07_heat", 12, "figure", {
        "title": "6. Collective variant heatmaps",
        "image": "mem3_collective_heatmaps.png",
        "caption": "Density and personal utility: initial → final",
    }),
    ("08_insights", 15, "bullets", {
        "title": "7. Insights",
        "lines": [
            "Prompt objectives strongly shape mobility and welfare",
            "Memory acts as a soft caution regularizer",
            "Notebook API token returned 401, so we used a local",
            "backend with the same interface for reproducibility",
        ],
    }),
    ("09_end", 8, "title", {
        "title": "Thanks for watching",
        "subtitle": "Code, slides, report, and video are in the ZIP",
        "lines": [
            "Run: cd option_a && python3 run_option_a.py",
            "AIE1901 Option A · Qiushi Zhang",
        ],
    }),
]

NARRATION = {
    "01_title": (
        "Hello. This is Qiushi Zhang's AIE 1901 final project. "
        "We chose Option A: run the Lab 5 L L M Schelling simulation and add extensions."
    ),
    "02_overview": (
        "Option A requires a working Lab 5 baseline and at least two suggested explorations. "
        "We study memory window length, conservative versus risk-taking prompts, "
        "and also collective utility and moving cost."
    ),
    "03_design": (
        "The Lab 5 framework keeps the modular Schelling package unchanged. "
        "Each step selects an agent and a target neighborhood, then asks an L L M style decision "
        "with densities, utilities, and short memory. The model must answer in JSON: move or stay."
    ),
    "04_baseline": (
        "Here is a local Lab 5 style baseline run. "
        "After twenty steps, densities redistribute as agents accept or reject moves."
    ),
    "05_moves": (
        "Comparing extensions, risk-taking agents relocate most often. "
        "Conservative and moving-cost prompts suppress mobility. "
        "Adding memory also slightly reduces the move ratio versus no memory."
    ),
    "06_utility": (
        "Global utility gains tell a complementary story. "
        "The collective prompt yields the largest welfare improvement, "
        "while risk-taking improves utility with much higher churn."
    ),
    "07_heat": (
        "These heatmaps show the collective variant. "
        "Final personal utilities become more favorable as community-aware decisions accumulate."
    ),
    "08_insights": (
        "Main insight: information and objectives inside the prompt dominate social outcomes. "
        "A practical challenge was an invalid notebook A P I token, so we used a local decision "
        "backend with the same interface for reproducible grading, with optional real A P I support."
    ),
    "09_end": (
        "Thank you for watching. The submission ZIP includes slides, report, video, Lab 5 files, "
        "and runnable Option A code. Please see the README to reproduce the experiments."
    ),
}


def font(size: int, bold: bool = False):
    path = (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    )
    return ImageFont.truetype(path, size=size)


def base_canvas():
    img = Image.new("RGB", (W, H), (248, 250, 252))
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, W, 10], fill=(31, 78, 121))
    draw.rectangle([0, H - 42, W, H], fill=(31, 78, 121))
    draw.text((36, H - 32), "AIE1901 Final · Option A · Lab5 Schelling", font=font(16), fill=(230, 238, 246))
    return img


def draw_wrapped(draw, text, xy, max_width, font_obj, fill, line_gap=8):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=font_obj) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    x, y = xy
    for line in lines:
        draw.text((x, y), line, font=font_obj, fill=fill)
        y += font_obj.size + line_gap
    return y


def render_title(payload):
    img = base_canvas()
    draw = ImageDraw.Draw(img)
    draw.text((80, 190), payload["title"], font=font(54, True), fill=(31, 78, 121))
    draw_wrapped(draw, payload["subtitle"], (80, 270), 1100, font(26), (50, 65, 85))
    y = 360
    for line in payload["lines"]:
        draw.text((80, y), line, font=font(22), fill=(70, 80, 95))
        y += 40
    return img


def render_bullets(payload):
    img = base_canvas()
    draw = ImageDraw.Draw(img)
    draw.text((60, 50), payload["title"], font=font(34, True), fill=(31, 78, 121))
    y = 130
    for line in payload["lines"]:
        draw.ellipse([68, y + 10, 84, y + 26], fill=(31, 78, 121))
        y = draw_wrapped(draw, line, (100, y), 1080, font(25), (35, 45, 60))
        y += 26
    return img


def render_figure(payload):
    img = base_canvas()
    draw = ImageDraw.Draw(img)
    draw.text((60, 36), payload["title"], font=font(30, True), fill=(31, 78, 121))
    plot = Image.open(FIG / payload["image"]).convert("RGB")
    plot.thumbnail((1160, 520), Image.Resampling.LANCZOS)
    img.paste(plot, ((W - plot.width) // 2, 90))
    draw.text((60, H - 78), payload.get("caption", ""), font=font(18), fill=(55, 65, 80))
    return img


def render_scene(kind, payload):
    if kind == "title":
        return render_title(payload)
    if kind == "bullets":
        return render_bullets(payload)
    return render_figure(payload)


async def synth_voice(text, out_mp3):
    import edge_tts
    await edge_tts.Communicate(text, voice="en-US-GuyNeural").save(str(out_mp3))


def ffprobe_duration(path: Path) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path)
    ], text=True).strip()
    return float(out)


def make_scene_clip(image, audio, out_mp4, min_duration):
    dur = max(min_duration, ffprobe_duration(audio) + 0.45)
    subprocess.check_call([
        "ffmpeg", "-y", "-loop", "1", "-i", str(image), "-i", str(audio),
        "-c:v", "libx264", "-tune", "stillimage", "-c:a", "aac", "-b:a", "128k",
        "-pix_fmt", "yuv420p", "-shortest", "-t", f"{dur:.2f}", "-r", str(FPS), str(out_mp4)
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return ffprobe_duration(out_mp4)


async def main():
    TMP.mkdir(parents=True, exist_ok=True)
    clips = []
    total = 0.0
    for scene_id, min_dur, kind, payload in SCENES:
        print(f"Rendering {scene_id} ...")
        png = TMP / f"{scene_id}.png"
        render_scene(kind, payload).save(png)
        mp3 = TMP / f"{scene_id}.mp3"
        await synth_voice(NARRATION[scene_id], mp3)
        clip = TMP / f"{scene_id}.mp4"
        dur = make_scene_clip(png, mp3, clip, min_duration=float(min_dur) * 0.5)
        total += dur
        clips.append(clip)
        print(f"  {dur:.1f}s total={total:.1f}s")

    concat = TMP / "concat.txt"
    concat.write_text("".join(f"file '{c.name}'\n" for c in clips), encoding="utf-8")
    subprocess.check_call([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
        "-c:v", "libx264", "-c:a", "aac", "-movflags", "+faststart",
        "-pix_fmt", "yuv420p", str(OUT)
    ], cwd=str(TMP), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"Wrote {OUT} ({ffprobe_duration(OUT):.1f}s)")


if __name__ == "__main__":
    asyncio.run(main())
