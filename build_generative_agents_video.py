#!/usr/bin/env python3
"""Build ≤3 min video: Generative Agents (Park et al.)."""

from __future__ import annotations

import asyncio
import math
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
TMP = ROOT / "_ga_video_build"
OUT = ROOT / "video.mp4"
W, H = 1280, 720
FPS = 30

SCENES = [
    ("01_title", 8, "title", {
        "eyebrow": "AIE1901 · LLM Social Simulation",
        "title": "Generative Agents",
        "subtitle": "Interactive Simulacra of Human Behavior",
        "lines": ["Park, O'Brien, Cai, Morris, Liang & Bernstein", "Stanford · UIST 2023"],
    }),
    ("02_idea", 14, "bullets", {
        "title": "The core idea",
        "lines": [
            "LLM agents that remember, reflect, and plan",
            "Not one-shot chatbots — long-horizon social beings",
            "Believable everyday behavior in an open sandbox",
            "Emergent coordination: invitations, relationships, routines",
        ],
    }),
    ("03_smallville", 16, "map", {
        "title": "Smallville sandbox",
        "caption": "25 agents · town map · stores, cafe, school, homes",
    }),
    ("04_arch", 16, "architecture", {
        "title": "Architecture loop",
    }),
    ("05_memory", 16, "memory", {
        "title": "Memory stream + retrieval",
    }),
    ("06_reflect_plan", 16, "reflect", {
        "title": "Reflection and planning",
    }),
    ("07_emerge", 14, "bullets", {
        "title": "What emerges",
        "lines": [
            "Agents diffuse a party invitation across the town",
            "Relationships and opinions evolve over time",
            "Coordination appears without hard-coded scripts",
            "Ablations show memory + reflection are essential",
        ],
    }),
    ("08_course", 12, "bullets", {
        "title": "Why this matters for AIE1901",
        "lines": [
            "Lab5/Option A also plugs LLMs into social simulation",
            "Generative Agents show the richer memory design path",
            "Key lesson: retrieval, reflection, and planning shape society",
            "Coursework explores prompting, memory, and evaluation",
        ],
    }),
    ("09_end", 8, "title", {
        "eyebrow": "Thanks for watching",
        "title": "Generative Agents",
        "subtitle": "Memory · Reflection · Planning · Action",
        "lines": ["Paper: arxiv.org/abs/2304.03442", "AIE1901 Final · Qiushi Zhang"],
    }),
]

NARRATION = {
    "01_title": (
        "This short video introduces Generative Agents: Interactive Simulacra of Human Behavior, "
        "the Stanford paper by Park and colleagues, for AIE 1901."
    ),
    "02_idea": (
        "The key idea is to build language-model agents that do more than reply once. "
        "They accumulate experience, form higher-level thoughts, make plans, and act in a shared world, "
        "producing believable everyday social behavior."
    ),
    "03_smallville": (
        "The authors place twenty-five agents in Smallville, a sandbox town with homes, a cafe, a store, "
        "and a school. Agents wake up, go to work, chat, and form relationships over multiple days."
    ),
    "04_arch": (
        "The architecture is a loop. Perception becomes observations in a memory stream. "
        "Retrieval selects relevant memories. Reflection synthesizes insights. Planning creates a daily agenda. "
        "Then the agent acts, and new observations flow back into memory."
    ),
    "05_memory": (
        "The memory stream stores natural-language observations with timestamps. "
        "Retrieval ranks memories by recency, importance, and relevance, so the model sees only what matters now "
        "instead of the entire life history."
    ),
    "06_reflect_plan": (
        "Periodically, agents reflect: they ask what is important from recent memories and write higher-level thoughts. "
        "Planning starts from a coarse day plan and recursively decomposes into concrete timed actions that can adapt."
    ),
    "07_emerge": (
        "With this architecture, social patterns emerge. For example, information about a Valentine's party "
        "spreads through conversations, and agents show up without a central controller. "
        "Ablation studies show that removing memory or reflection hurts believability."
    ),
    "08_course": (
        "For AIE 1901, Generative Agents provide the blueprint for LLM social simulation. "
        "Our Lab 5 and Option A experiments explore related ideas: prompting, memory windows, and social objectives. "
        "The deeper lesson is that architecture around the model is as important as the model itself."
    ),
    "09_end": (
        "Thank you for watching. The paper is available on arXiv as 2304.03442. "
        "Memory, reflection, planning, and action — that is the Generative Agents recipe."
    ),
}


def font(size: int, bold: bool = False):
    path = (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    )
    return ImageFont.truetype(path, size=size)


def canvas():
    img = Image.new("RGB", (W, H), (12, 18, 28))
    draw = ImageDraw.Draw(img)
    # soft vignette bars
    draw.rectangle([0, 0, W, 8], fill=(46, 196, 140))
    draw.rectangle([0, H - 46, W, H], fill=(20, 30, 44))
    draw.text((28, H - 34), "Generative Agents · Park et al. · AIE1901", font=font(15), fill=(170, 190, 210))
    return img, draw


def wrapped(draw, text, xy, max_w, fnt, fill, gap=8):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    x, y = xy
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += fnt.size + gap
    return y


def render_title(p):
    img, draw = canvas()
    draw.text((70, 150), p["eyebrow"], font=font(18), fill=(120, 180, 160))
    draw.text((70, 190), p["title"], font=font(64, True), fill=(236, 244, 255))
    wrapped(draw, p["subtitle"], (70, 275), 1100, font(28), (180, 200, 220))
    y = 370
    for line in p["lines"]:
        draw.text((70, y), line, font=font(22), fill=(150, 170, 190))
        y += 38
    return img


def render_bullets(p):
    img, draw = canvas()
    draw.text((60, 48), p["title"], font=font(34, True), fill=(236, 244, 255))
    y = 130
    for line in p["lines"]:
        draw.ellipse([70, y + 10, 88, y + 28], fill=(46, 196, 140))
        y = wrapped(draw, line, (108, y), 1040, font(26), (220, 230, 240))
        y += 28
    return img


def render_map(p):
    img, draw = canvas()
    draw.text((60, 40), p["title"], font=font(32, True), fill=(236, 244, 255))
    # town board
    board = (70, 100, 1210, 560)
    draw.rounded_rectangle(board, radius=18, fill=(24, 36, 52), outline=(55, 80, 100), width=2)
    places = [
        (120, 150, "House A"), (320, 150, "House B"), (520, 150, "Park"), (760, 150, "School"),
        (120, 320, "Store"), (360, 320, "Hobbs Cafe"), (640, 320, "Library"), (900, 320, "House C"),
        (220, 450, "Street"), (520, 450, "Plaza"), (820, 450, "Office"),
    ]
    agents = [
        (150, 210), (360, 210), (560, 220), (810, 210),
        (180, 380), (430, 390), (690, 380), (960, 380),
        (280, 510), (580, 510), (880, 510),
        (500, 280), (300, 280), (700, 250), (950, 250),
    ]
    for x, y, name in places:
        draw.rounded_rectangle([x, y, x + 150, y + 70], radius=10, fill=(35, 55, 75), outline=(70, 110, 130))
        draw.text((x + 14, y + 22), name, font=font(16, True), fill=(210, 230, 245))
    for i, (x, y) in enumerate(agents):
        color = (80, 200, 160) if i % 3 else (110, 180, 255)
        draw.ellipse([x, y, x + 16, y + 16], fill=color)
    draw.text((70, 580), p["caption"], font=font(18), fill=(150, 175, 195))
    return img


def render_architecture(p):
    img, draw = canvas()
    draw.text((60, 40), p["title"], font=font(32, True), fill=(236, 244, 255))
    boxes = [
        (80, 180, "Perceive"),
        (300, 180, "Memory\nStream"),
        (520, 180, "Retrieve"),
        (740, 180, "Reflect"),
        (960, 180, "Plan &\nAct"),
    ]
    for x, y, text in boxes:
        draw.rounded_rectangle([x, y, x + 180, y + 140], radius=14, fill=(30, 48, 68), outline=(46, 196, 140), width=2)
        # center multiline
        lines = text.split("\n")
        ty = y + 45 if len(lines) == 1 else y + 35
        for line in lines:
            tw = draw.textlength(line, font=font(22, True))
            draw.text((x + (180 - tw) / 2, ty), line, font=font(22, True), fill=(230, 240, 250))
            ty += 32
    for x in [260, 480, 700, 920]:
        draw.polygon([(x, 245), (x + 28, 255), (x, 265)], fill=(46, 196, 140))
    draw.text((80, 380), "Observations enter memory; retrieval feeds reflection and planning; actions create new observations.",
              font=font(18), fill=(160, 185, 205))
    draw.rounded_rectangle([80, 440, 1200, 560], radius=12, fill=(22, 34, 48), outline=(60, 90, 110))
    draw.text((110, 470), "Key design claim: surround the LLM with durable memory + reflection + planning,", font=font(20), fill=(210, 225, 240))
    draw.text((110, 510), "so agents stay coherent across days, not just single prompts.", font=font(20), fill=(210, 225, 240))
    return img


def render_memory(p):
    img, draw = canvas()
    draw.text((60, 40), p["title"], font=font(32, True), fill=(236, 244, 255))
    # stream panel
    draw.rounded_rectangle([60, 110, 720, 600], radius=14, fill=(22, 34, 48), outline=(60, 90, 110))
    draw.text((85, 130), "Memory stream (Isabella)", font=font(20, True), fill=(46, 196, 140))
    memories = [
        "sets out pastries at Hobbs Cafe",
        "sees Maria studying chemistry",
        "talks with Maria about a Valentine party",
        "notices the refrigerator is empty",
        "plans to invite friends this afternoon",
    ]
    y = 180
    for i, m in enumerate(memories, 1):
        draw.rounded_rectangle([85, y, 690, y + 58], radius=8, fill=(32, 50, 70))
        draw.text((105, y + 16), f"{i}. {m}", font=font(18), fill=(220, 230, 240))
        y += 70
    # retrieval scores
    draw.rounded_rectangle([760, 110, 1220, 600], radius=14, fill=(22, 34, 48), outline=(60, 90, 110))
    draw.text((790, 130), "Retrieval score", font=font(20, True), fill=(46, 196, 140))
    metrics = [("Recency", 0.82), ("Importance", 0.64), ("Relevance", 0.91)]
    y = 210
    for name, val in metrics:
        draw.text((790, y), name, font=font(18), fill=(190, 210, 225))
        draw.rounded_rectangle([790, y + 30, 1160, y + 52], radius=8, fill=(35, 55, 75))
        draw.rounded_rectangle([790, y + 30, 790 + int(370 * val), y + 52], radius=8, fill=(46, 196, 140))
        draw.text((1170, y + 30), f"{val:.2f}", font=font(16), fill=(180, 200, 220))
        y += 100
    draw.text((790, 520), "score = α_r·recency + α_i·importance + α_v·relevance", font=font(14), fill=(140, 165, 185))
    return img


def render_reflect(p):
    img, draw = canvas()
    draw.text((60, 40), p["title"], font=font(32, True), fill=(236, 244, 255))
    # left reflection
    draw.rounded_rectangle([60, 110, 620, 600], radius=14, fill=(22, 34, 48), outline=(60, 90, 110))
    draw.text((90, 135), "Reflection", font=font(22, True), fill=(46, 196, 140))
    draw.text((90, 185), "Question to self:", font=font(16), fill=(150, 175, 195))
    wrapped(draw, "What are the 3 most salient high-level insights given recent memories?", (90, 215), 480, font(18), (220, 230, 240), gap=6)
    draw.text((90, 310), "Example insight:", font=font(16), fill=(150, 175, 195))
    wrapped(draw, "Maria is dedicated to studying; inviting her requires respecting her exam schedule.", (90, 345), 480, font(20), (230, 240, 250), gap=8)
    draw.text((90, 460), "Reflections are stored back into memory", font=font(16), fill=(150, 175, 195))
    draw.text((90, 495), "and can be retrieved later for decisions.", font=font(16), fill=(150, 175, 195))

    # right planning
    draw.rounded_rectangle([660, 110, 1220, 600], radius=14, fill=(22, 34, 48), outline=(60, 90, 110))
    draw.text((690, 135), "Planning", font=font(22, True), fill=(46, 196, 140))
    plan = [
        ("08:00", "Open cafe, prepare pastries"),
        ("12:00", "Serve lunch customers"),
        ("15:00", "Invite friends to Valentine party"),
        ("18:00", "Decorate cafe for evening"),
        ("21:00", "Close shop, reflect on day"),
    ]
    y = 190
    for t, a in plan:
        draw.rounded_rectangle([690, y, 1190, y + 58], radius=8, fill=(32, 50, 70))
        draw.text((710, y + 16), t, font=font(18, True), fill=(46, 196, 140))
        draw.text((810, y + 16), a, font=font(18), fill=(220, 230, 240))
        y += 70
    return img


def render_scene(kind, payload):
    if kind == "title":
        return render_title(payload)
    if kind == "bullets":
        return render_bullets(payload)
    if kind == "map":
        return render_map(payload)
    if kind == "architecture":
        return render_architecture(payload)
    if kind == "memory":
        return render_memory(payload)
    if kind == "reflect":
        return render_reflect(payload)
    raise ValueError(kind)


async def synth(text, path: Path):
    import edge_tts
    await edge_tts.Communicate(text, voice="en-US-GuyNeural").save(str(path))


def duration(path: Path) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path)
    ], text=True).strip()
    return float(out)


def make_clip(png: Path, mp3: Path, mp4: Path, min_dur: float) -> float:
    dur = max(min_dur, duration(mp3) + 0.4)
    subprocess.check_call([
        "ffmpeg", "-y", "-loop", "1", "-i", str(png), "-i", str(mp3),
        "-c:v", "libx264", "-tune", "stillimage", "-c:a", "aac", "-b:a", "128k",
        "-pix_fmt", "yuv420p", "-shortest", "-t", f"{dur:.2f}", "-r", str(FPS), str(mp4)
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return duration(mp4)


async def main():
    TMP.mkdir(parents=True, exist_ok=True)
    clips = []
    total = 0.0
    for sid, min_dur, kind, payload in SCENES:
        print(f"Rendering {sid} ...")
        png = TMP / f"{sid}.png"
        render_scene(kind, payload).save(png)
        mp3 = TMP / f"{sid}.mp3"
        await synth(NARRATION[sid], mp3)
        mp4 = TMP / f"{sid}.mp4"
        d = make_clip(png, mp3, mp4, min_dur * 0.45)
        total += d
        clips.append(mp4)
        print(f"  {d:.1f}s total={total:.1f}s")

    concat = TMP / "concat.txt"
    concat.write_text("".join(f"file '{c.name}'\n" for c in clips), encoding="utf-8")
    subprocess.check_call([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
        "-c:v", "libx264", "-c:a", "aac", "-movflags", "+faststart",
        "-pix_fmt", "yuv420p", str(OUT)
    ], cwd=str(TMP), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"Wrote {OUT} ({duration(OUT):.1f}s)")


if __name__ == "__main__":
    asyncio.run(main())
