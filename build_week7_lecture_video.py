#!/usr/bin/env python3
"""Build ~20 min Chinese lecture video for AIE1001 Lecture 7 OOP."""

from __future__ import annotations

import asyncio
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
TMP = ROOT / "_week7_video_build"
OUT = ROOT / "lecture_week7" / "week7_oop_lecture_zh.mp4"
TRANSCRIPT = ROOT / "docs" / "week7-oop-lecture-script-20min-zh.md"
W, H, FPS = 1280, 720, 30
VOICE = "zh-CN-YunyangNeural"
RATE = "-28%"

# Each scene: id, kind, min_dur_hint, payload, narration
# kind: title | bullets | twocol | pitfalls

SCENES: list[tuple] = []


def font(size: int, bold: bool = False):
    # Prefer CJK-capable fonts
    cjk = "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf"
    lat_b = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    lat = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    path = cjk if Path(cjk).exists() else (lat_b if bold else lat)
    return ImageFont.truetype(path, size=size)


def base(title_bar: str = "AIE1001 第7讲 · 面向对象编程 OOP"):
    img = Image.new("RGB", (W, H), (246, 249, 252))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 8], fill=(14, 70, 120))
    d.rectangle([0, H - 48, W, H], fill=(14, 70, 120))
    d.text((28, H - 34), title_bar, font=font(16), fill=(230, 238, 246))
    # left accent
    d.rectangle([0, 8, 10, H - 48], fill=(42, 140, 150))
    return img, d


def wrap(d, text, max_w, fnt):
    # character-aware wrap for Chinese
    lines, cur = [], ""
    for ch in text:
        trial = cur + ch
        if d.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = ch
    if cur:
        lines.append(cur)
    return lines


def draw_title_block(d, title, y=40):
    d.text((40, y), title, font=font(34, True), fill=(14, 70, 120))
    d.rectangle([40, y + 48, 220, y + 54], fill=(42, 140, 150))


def render_title(payload):
    img, d = base()
    d.text((80, 200), payload["title"], font=font(48, True), fill=(14, 70, 120))
    y = 280
    for line in payload.get("lines", []):
        for wl in wrap(d, line, 1100, font(24)):
            d.text((80, y), wl, font=font(24), fill=(50, 70, 90))
            y += 38
        y += 8
    return img


def render_bullets(payload):
    img, d = base()
    draw_title_block(d, payload["title"])
    y = 120
    f = font(22)
    for item in payload["lines"]:
        bullet = "▸ " if not item.startswith("  ") else "    • "
        text = item[2:] if item.startswith("  ") else item
        wrapped = wrap(d, bullet + text, 1180, f)
        for i, wl in enumerate(wrapped):
            line = wl if i == 0 else ("  " + wl)
            d.text((40, y), line, font=f, fill=(30, 45, 65))
            y += 34
        y += 8
        if y > H - 70:
            break
    return img


def render_pitfalls(payload):
    img, d = base()
    draw_title_block(d, payload["title"])
    y = 110
    # warning box
    d.rounded_rectangle([36, y, W - 36, H - 70], radius=16, fill=(255, 248, 240), outline=(210, 120, 60), width=3)
    y += 24
    f = font(21)
    for item in payload["lines"]:
        prefix = "易错 " if item.startswith("!") else "▸ "
        text = item[1:] if item.startswith("!") else item
        wrapped = wrap(d, prefix + text, 1160, f)
        for i, wl in enumerate(wrapped):
            line = wl if i == 0 else ("  " + wl)
            d.text((56, y), line, font=f, fill=(90, 40, 20) if item.startswith("!") else (40, 50, 60))
            y += 32
        y += 6
        if y > H - 90:
            break
    return img


def render_code(payload):
    img, d = base()
    draw_title_block(d, payload["title"])
    d.rounded_rectangle([40, 110, W - 40, H - 70], radius=12, fill=(24, 36, 48))
    y = 130
    f = font(20)
    for line in payload["code"]:
        d.text((60, y), line, font=f, fill=(210, 230, 245))
        y += 30
    return img


def render_scene(kind, payload):
    if kind == "title":
        return render_title(payload)
    if kind == "pitfalls":
        return render_pitfalls(payload)
    if kind == "code":
        return render_code(payload)
    return render_bullets(payload)


def build_scenes():
    from lecture_week7.scenes_data import build_scenes as _build
    return _build()



async def synth(text: str, mp3: Path):
    import edge_tts
    communicate = edge_tts.Communicate(text, voice=VOICE, rate=RATE)
    await communicate.save(str(mp3))


def ffprobe_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(path),
        ],
        text=True,
    ).strip()
    return float(out)


def make_clip(image: Path, audio: Path, out_mp4: Path, min_duration: float) -> float:
    dur = max(min_duration, ffprobe_duration(audio) + 0.55)
    subprocess.check_call(
        [
            "ffmpeg", "-y", "-loop", "1", "-i", str(image), "-i", str(audio),
            "-c:v", "libx264", "-tune", "stillimage", "-c:a", "aac", "-b:a", "128k",
            "-pix_fmt", "yuv420p", "-shortest", "-t", f"{dur:.2f}", "-r", str(FPS),
            str(out_mp4),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return ffprobe_duration(out_mp4)


def write_transcript(scenes):
    lines = [
        "# AIE1001 第7讲 OOP 中文讲课稿（约20分钟）",
        "",
        "> 对应视频：`lecture_week7/week7_oop_lecture_zh.mp4`",
        "> 基于课件 week7_1，含扩展讲解与易错点专题。",
        "",
    ]
    for sid, _, kind, payload, narr in scenes:
        title = payload.get("title", sid)
        lines.append(f"## {sid} · {title}")
        lines.append("")
        lines.append(narr)
        lines.append("")
    TRANSCRIPT.parent.mkdir(parents=True, exist_ok=True)
    TRANSCRIPT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {TRANSCRIPT}")


async def main():
    scenes = build_scenes()
    write_transcript(scenes)
    TMP.mkdir(parents=True, exist_ok=True)
    OUT.parent.mkdir(parents=True, exist_ok=True)

    clips = []
    total = 0.0
    for sid, min_dur, kind, payload, narr in scenes:
        print(f"Rendering {sid} ...")
        png = TMP / f"{sid}.png"
        render_scene(kind, payload).save(png)
        mp3 = TMP / f"{sid}.mp3"
        await synth(narr, mp3)
        clip = TMP / f"{sid}.mp4"
        dur = make_clip(png, mp3, clip, min_duration=float(min_dur) * 0.35)
        total += dur
        clips.append(clip)
        print(f"  {dur:.1f}s  cumulative={total/60:.2f} min")

    concat = TMP / "concat.txt"
    concat.write_text("".join(f"file '{c.name}'\n" for c in clips), encoding="utf-8")
    subprocess.check_call(
        [
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
            "-c:v", "libx264", "-c:a", "aac", "-movflags", "+faststart",
            "-pix_fmt", "yuv420p", str(OUT),
        ],
        cwd=str(TMP),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    final = ffprobe_duration(OUT)
    print(f"Wrote {OUT} ({final:.1f}s = {final/60:.2f} min)")


if __name__ == "__main__":
    asyncio.run(main())
