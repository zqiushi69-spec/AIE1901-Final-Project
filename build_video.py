#!/usr/bin/env python3
"""Build ≤3 min Option B summary video.mp4 (SummitSim)."""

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
        "title": "SummitSim",
        "subtitle": "AIE1901 Final Project — Option B",
        "lines": [
            "Multilingual LLM conference with 10 delegates",
            "CUHK Shenzhen · Qiushi Zhang",
        ],
    }),
    ("02_overview", 14, "bullets", {
        "title": "1. Scenario overview",
        "lines": [
            "Ten people: five men and five women",
            "Country pairs from China, Korea, Japan, UK, and USA",
            "Each delegate is multilingual and debates AI governance",
            "Five agenda rounds end in a joint-council vote",
        ],
    }),
    ("03_design", 14, "figure", {
        "title": "2. System design",
        "image": "architecture.png",
        "caption": "Profiles → agenda → language choice → LLM JSON turn → metrics",
    }),
    ("04_compare", 14, "figure", {
        "title": "3. Experiment variants",
        "image": "compare_variants.png",
        "caption": "English-only vs multilingual vs facilitated; memory 0/3/10",
    }),
    ("05_lang", 12, "figure", {
        "title": "4. Language diversity in multilingual mode",
        "image": "multilingual_mem3_languages.png",
        "caption": "Chinese, Korean, Japanese, and English all appear on the floor",
    }),
    ("06_stance", 13, "figure", {
        "title": "5. Stance trajectories",
        "image": "multilingual_mem3_stances.png",
        "caption": "Memory and dialogue shift stances toward cooperation",
    }),
    ("07_votes", 12, "figure", {
        "title": "6. Closing votes",
        "image": "multilingual_mem3_votes.png",
        "caption": "Primary multilingual run: mostly yes / conditional, no hard nos",
    }),
    ("08_insights", 15, "bullets", {
        "title": "7. Insights",
        "lines": [
            "English-only reduces linguistic diversity to one language",
            "Multilingual turns raise both diversity and consensus",
            "Facilitation and longer memory further lift agreement",
            "Prompted cultural personas make deliberation measurable",
        ],
    }),
    ("09_end", 8, "title", {
        "title": "Thanks for watching",
        "subtitle": "Code, slides, and video are in the submission ZIP",
        "lines": [
            "Run: cd option_b && python3 run_option_b.py",
            "AIE1901 Option B · SummitSim · Qiushi Zhang",
        ],
    }),
]

NARRATION = {
    "01_title": (
        "Hello. This is Qiushi Zhang's AIE 1901 final project. "
        "We chose Option B and built SummitSim, a from-scratch L L M social simulation."
    ),
    "02_overview": (
        "The scenario is an international A I governance conference. "
        "There are ten delegates: five men and five women. "
        "Each pair comes from China, Korea, Japan, the United Kingdom, or the United States. "
        "They are multilingual and discuss five agenda topics before a closing vote."
    ),
    "03_design": (
        "Architecturally, each agent has a persona, languages, cultural values, and a stance score. "
        "Each round, the system chooses a speaking language, builds an L L M prompt with memory, "
        "and requires structured JSON: an utterance, language used, stance update, and council vote."
    ),
    "04_compare": (
        "We compare three language policies: English only, free multilingual exchange, "
        "and facilitated mediation. We also ablate memory window sizes of zero, three, and ten. "
        "Facilitation and longer memory increase consensus scores."
    ),
    "05_lang": (
        "In the multilingual setting, Chinese, Korean, Japanese, and English all appear. "
        "Forcing English collapses diversity to a single language."
    ),
    "06_stance": (
        "Stance trajectories show how dialogue moves agents between nationalist and globalist poles. "
        "Shared memory softens extremes over successive rounds."
    ),
    "07_votes": (
        "In the primary multilingual run, closing votes concentrate on yes and conditional support "
        "for a joint multilingual governance council."
    ),
    "08_insights": (
        "Main insight: language policy is not only communication convenience; "
        "it changes measured social outcomes. Multilingual agency plus light facilitation "
        "improves consensus without erasing cultural voice."
    ),
    "09_end": (
        "Thank you for watching. The submission includes slides, video, README, "
        "and runnable Option B code under the option_b folder."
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
    draw.text(
        (36, H - 32),
        "AIE1901 Final · Option B · SummitSim",
        font=font(16),
        fill=(230, 238, 246),
    )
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
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return float(out)


def make_scene_clip(image, audio, out_mp4, min_duration):
    dur = max(min_duration, ffprobe_duration(audio) + 0.45)
    subprocess.check_call(
        [
            "ffmpeg",
            "-y",
            "-loop",
            "1",
            "-i",
            str(image),
            "-i",
            str(audio),
            "-c:v",
            "libx264",
            "-tune",
            "stillimage",
            "-c:a",
            "aac",
            "-b:a",
            "128k",
            "-pix_fmt",
            "yuv420p",
            "-shortest",
            "-t",
            f"{dur:.2f}",
            "-r",
            str(FPS),
            str(out_mp4),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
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
    subprocess.check_call(
        [
            "ffmpeg",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat),
            "-c:v",
            "libx264",
            "-c:a",
            "aac",
            "-movflags",
            "+faststart",
            "-pix_fmt",
            "yuv420p",
            str(OUT),
        ],
        cwd=str(TMP),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    print(f"Wrote {OUT} ({ffprobe_duration(OUT):.1f}s)")


if __name__ == "__main__":
    asyncio.run(main())
