#!/usr/bin/env python3
"""Render the SmartCharge Price-Optimized Charging infographic video.

Reads the centralized project data (``project/data.json``) and produces:

* ``renders/final.mp4``        - H.264 / MP4, 1920x1080, 60 fps, ~33 s
* ``renders/preview.mp4``      - preview render (copy of the final render)
* ``renders/contact-sheet.png`` - visual overview of the final video

Frames are drawn with Pillow and piped to FFmpeg.  The background music is
synthesized (no licensed track is available offline); see
``reports/quality-check.md``.
"""

import io
import json
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

# --------------------------------------------------------------------------
# Paths / constants
# --------------------------------------------------------------------------

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(ROOT, "project", "data.json")
OUT_DIR = os.path.join(ROOT, "renders")

W, H = 1920, 1080
FPS = 60
DURATION = 33.0
BG = (10, 10, 10)

PALETTE = {
    "dark_green": (13, 90, 39),
    "teal": (26, 122, 126),
    "light_blue": (42, 157, 143),
    "accent_green": (46, 204, 113),
    "accent_orange": (230, 126, 34),
    "accent_red": (192, 57, 43),
    "text_primary": (236, 240, 241),
    "text_secondary": (127, 140, 141),
}


# --------------------------------------------------------------------------
# Fonts / cached text layers
# --------------------------------------------------------------------------

_FONTS = {}


def _find_font(bold):
    import glob

    pattern = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    for root in ("/usr/share/fonts", "/usr/local/share/fonts"):
        hits = sorted(glob.glob(os.path.join(root, "truetype", "*", pattern)))
        if hits:
            return hits[0]
    raise RuntimeError("Could not locate %s" % pattern)


def get_font(size, bold=False):
    key = (size, bold)
    if key not in _FONTS:
        _FONTS[key] = ImageFont.truetype(_find_font(bold), size)
    return _FONTS[key]


_TEXT_CACHE = {}


def text_layer(el):
    """Render a text element once and cache the RGBA layer."""
    key = (el["text"], el["size"], el.get("bold", False), el["color"])
    if key in _TEXT_CACHE:
        return _TEXT_CACHE[key]
    font = get_font(el["size"], el.get("bold", False))
    text = el["text"]
    w = int(font.getlength(text)) + 20
    im = Image.new("RGBA", (max(w, 1), el["size"] * 2 + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((10, 5), text, font=font, fill=el["color"])
    _TEXT_CACHE[key] = im
    return im


# --------------------------------------------------------------------------
# Element helpers
# --------------------------------------------------------------------------


def text(text, pos, size, color, start, bold=False, fade=None, center_x=None):
    el = {
        "kind": "text",
        "text": text,
        "pos": pos,
        "size": size,
        "color": color,
        "start": start,
        "bold": bold,
    }
    if center_x is not None:
        el["center_x"] = center_x
    if fade is not None:
        el["fade"] = fade
    return el


def vbar(x, y_top, w, h, color, start):
    return {"kind": "vbar", "x": x, "y": y_top, "w": w, "h": h, "color": color, "start": start}


def circle(cx, cy, r, color, start, outline=None, width=1):
    return {
        "kind": "circle",
        "cx": cx,
        "cy": cy,
        "r": r,
        "color": color,
        "outline": outline,
        "width": width,
        "start": start,
    }


def rect(x, y, w, h, color, start, outline=None, width=1):
    return {"kind": "rect", "x": x, "y": y, "w": w, "h": h, "color": color, "outline": outline, "width": width, "start": start}


def roundrect(x, y, w, h, radius, fill, start, outline=None, width=1):
    return {
        "kind": "roundrect",
        "x": x,
        "y": y,
        "w": w,
        "h": h,
        "radius": radius,
        "fill": fill,
        "outline": outline,
        "width": width,
        "start": start,
    }


def line(x1, y1, x2, y2, color, start, width=1):
    return {"kind": "line", "x1": x1, "y1": y1, "x2": x2, "y2": y2, "color": color, "width": width, "start": start}


def rectframe(x, y, w, h, color, start, width=3):
    return {"kind": "rectframe", "x": x, "y": y, "w": w, "h": h, "color": color, "width": width, "start": start}


def scan(x0, x1, y1, y2, color, start, end):
    return {"kind": "scan", "x0": x0, "x1": x1, "y1": y1, "y2": y2, "color": color, "start": start, "end": end}


# --------------------------------------------------------------------------
# Scene construction
# --------------------------------------------------------------------------


class Scene:
    def __init__(self, name, start, end):
        self.name = name
        self.start = start
        self.end = end
        self.els = []


def bar_geometry(i, price, min_idx, max_idx, base_y=760):
    """Geometry for hourly period ``i``: (x, y_top, w, h, color)."""
    x = 300 + i * 110
    w = 60
    p = price[i]
    h = int(round(20 + (p["priceIndex"] - min_idx) / float(max_idx - min_idx) * 260))
    y_top = base_y - h
    color = PALETTE["accent_orange"] if p["expensive"] else PALETTE["accent_green"]
    return x, y_top, w, h, color


def add_price_bars(scene, price, min_idx, max_idx, base_y, first_start, step, stagger):
    """Add the 12 hourly price bars (with value labels) to a scene."""
    for i, p in enumerate(price):
        x, y_top, w, h, color = bar_geometry(i, price, min_idx, max_idx, base_y=base_y)
        start = first_start + i * step if stagger else first_start
        scene.els.append(vbar(x, y_top, w, h, color, start))
        scene.els.append(text(str(p["priceIndex"]), (x + 5, base_y + h + 14), 16, PALETTE["text_secondary"], start))


def add_cheapest_frames(scene, price, cheapest_idx, min_idx, max_idx, base_y):
    for i in cheapest_idx:
        x, y_top, w, h, color = bar_geometry(i, price, min_idx, max_idx, base_y=base_y)
        scene.els.append(rectframe(x - 6, y_top - 6, w + 12, h + 12, PALETTE["accent_green"], scene.start + 0.2))


def build_scenes(price, cheapest, cheapest_idx):
    min_idx = min(p["priceIndex"] for p in price)
    max_idx = max(p["priceIndex"] for p in price)
    immediate_periods = [p["hour"] for p in price[:6]]

    # Scene 1: the problem (0-5s)
    s1 = Scene("Scene 1: The Problem", 0.0, 5.0)
    add_price_bars(s1, price, min_idx, max_idx, base_y=700, first_start=0.5, step=0.35, stagger=True)
    s1.els.append(text("Electricity prices change throughout the day.", (960, 200), 32, PALETTE["text_primary"], 0.5))
    s1.els.append(text("Why charge when electricity is expensive?", (960, 260), 24, PALETTE["text_secondary"], 0.8))

    # Scene 2: introduce SmartCharge (5-10s)
    s2 = Scene("Scene 2: SmartCharge Introduction", 5.0, 10.0)
    s2.els.append(roundrect(480, 250, 960, 560, 18, PALETTE["dark_green"], 5.0, outline=PALETTE["teal"]))
    s2.els.append(text("SmartCharge", (960, 300), 36, PALETTE["text_primary"], 5.0, bold=True))
    s2.els.append(text("Price-Optimized Charging", (960, 352), 24, PALETTE["accent_green"], 5.2))
    for k, hh in enumerate(cheapest):
        y = 400 + k * 48
        s2.els.append(circle(520, y + 14, 10, PALETTE["accent_green"], 5.0))
        s2.els.append(text(hh, (545, y), 22, PALETTE["text_primary"], 5.0))
    for k, hh in enumerate(cheapest):
        y = 830 + k * 48
        s2.els.append(circle(520, y + 14, 10, PALETTE["accent_green"], 5.0))
        s2.els.append(text(hh, (545, y), 22, PALETTE["text_primary"], 5.0))
    s2.els.append(text("Let SmartCharge find the best time to charge.", (960, 180), 32, PALETTE["text_primary"], 5.5))
    s2.els.append(text("Price-Optimized Charging", (960, 240), 28, PALETTE["accent_green"], 5.8, bold=True))

    # Scene 3: charging requirements (10-16s)
    s3 = Scene("Scene 3: Charging Requirements", 10.0, 16.0)
    s3.els.append(line(300, 520, 1620, 520, PALETTE["teal"], 10.0, width=3))
    s3.els.append(circle(300, 520, 14, PALETTE["teal"], 10.0))
    s3.els.append(text("19:00", (270, 548), 20, PALETTE["teal"], 10.0))
    s3.els.append(circle(1620, 520, 14, PALETTE["accent_orange"], 10.0))
    s3.els.append(text("07:00", (1590, 548), 20, PALETTE["accent_orange"], 10.0))
    s3.els.append(scan(300, 1620, 505, 545, PALETTE["accent_green"], 10.0, 16.0))
    add_price_bars(s3, price, min_idx, max_idx, base_y=760, first_start=10.2, step=0.3, stagger=True)
    add_cheapest_frames(s3, price, cheapest_idx, min_idx, max_idx, base_y=760)
    s3.els.append(text("12 hours available.", (960, 180), 32, PALETTE["text_primary"], 10.2))
    s3.els.append(text("6 cheapest hours selected.", (960, 230), 32, PALETTE["text_primary"], 10.5))
    s3.els.append(text("Charging automatically follows the best prices.", (960, 280), 24, PALETTE["text_secondary"], 10.8))

    # Scene 4: optimization process (16-26s)
    s4 = Scene("Scene 4: Optimization Process", 16.0, 26.0)
    s4.els.append(roundrect(480, 250, 620, 430, 16, PALETTE["dark_green"], 16.0, outline=PALETTE["teal"]))
    s4.els.append(text("6 cheapest hours identified", (500, 295), 30, PALETTE["accent_green"], 16.0, bold=True))
    s4.els.append(text("Total selected duration: 6 hours", (500, 350), 22, PALETTE["text_primary"], 16.0))
    for k, hh in enumerate(cheapest):
        s4.els.append(text(hh, (500, 400 + k * 40), 22, PALETTE["text_primary"], 16.0))
    s4.els.append(text("Now comparing charging strategies...", (1100, 295), 26, PALETTE["text_primary"], 16.0))
    s4.els.append(text("Average price index: 67.5 (immediate)", (1100, 360), 22, PALETTE["accent_orange"], 16.0))
    s4.els.append(text("Average price index: 54.17 (optimized)", (1100, 400), 22, PALETTE["accent_green"], 16.0))

    # Scene 5: strategy comparison (26-31s)
    s5 = Scene("Scene 5: Strategy Comparison", 26.0, 31.0)
    s5.els.append(roundrect(300, 250, 560, 430, 16, PALETTE["dark_green"], 26.0, outline=PALETTE["accent_orange"]))
    s5.els.append(text("Strategy A: Immediate Charging", (320, 295), 26, PALETTE["accent_orange"], 26.0, bold=True))
    for k, hh in enumerate(immediate_periods):
        s5.els.append(text(hh, (320, 340 + k * 40), 22, PALETTE["text_primary"], 26.0))
    s5.els.append(text("Average price index: 67.5", (320, 340 + len(immediate_periods) * 40 + 10), 24, PALETTE["accent_orange"], 26.0))
    s5.els.append(roundrect(1060, 250, 560, 430, 16, PALETTE["dark_green"], 26.0, outline=PALETTE["accent_green"]))
    s5.els.append(text("Strategy B: Price-Optimized Charging", (1080, 295), 26, PALETTE["accent_green"], 26.0, bold=True))
    for k, hh in enumerate(cheapest):
        s5.els.append(text(hh, (1080, 340 + k * 40), 22, PALETTE["text_primary"], 26.0))
    s5.els.append(text("Average price index: 54.17", (1080, 340 + len(cheapest) * 40 + 10), 24, PALETTE["accent_green"], 26.0))
    s5.els.append(text("Same charging time. Lower electricity cost.", (960, 700), 32, PALETTE["text_primary"], 26.5))
    s5.els.append(text("19.7% lower average price", (960, 760), 28, PALETTE["accent_green"], 27.0, bold=True))
    s5.els.append(text("Illustrative example based on normalized price indices. Actual savings depend on market prices, tariffs and charging conditions.", (960, 950), 18, PALETTE["text_secondary"], 29.5))

    # Scene 6: closing (31-35s)
    s6 = Scene("Scene 6: Closing", 31.0, 35.0)
    s6.els.append(circle(960, 520, 60, None, 31.0, outline=PALETTE["accent_green"], width=4))
    s6.els.append(text("SmartCharge", (900, 470), 28, PALETTE["accent_green"], 31.0, bold=True))
    s6.els.append(text("Your car is ready when you are.", (960, 300), 32, PALETTE["text_primary"], 31.0))
    s6.els.append(text("SmartCharge — Smarter charging. Lower costs.", (960, 360), 24, PALETTE["accent_green"], 31.5))
    s6.els.append(text("https://smartcharge.it.com/en/smart-charging/", (960, 700), 20, PALETTE["text_primary"], 32.0))
    s6.els.append(roundrect(880, 830, 160, 70, 10, None, 32.0, outline=PALETTE["text_secondary"], width=2))
    s6.els.append(rect(900, 850, 120, 34, PALETTE["accent_green"], 32.0))

    return [s1, s2, s3, s4, s5, s6]


# --------------------------------------------------------------------------
# Frame rendering
# --------------------------------------------------------------------------


def draw_element(img, d, el, t):
    kind = el["kind"]
    if t < el["start"]:
        return
    if kind == "text":
        layer = text_layer(el)
        x, y = el["pos"]
        if "center_x" in el:
            x = el["center_x"] - layer.width // 2
        alpha = 1.0
        if "fade" in el:
            alpha = min(1.0, max(0.0, (t - el["start"]) / el["fade"]))
        if alpha <= 0:
            return
        mask = layer.copy()
        mask.putalpha(int(round(alpha * 255)))
        img.paste(layer, (x, y), mask)
        return
    if kind == "vbar":
        d.rectangle([el["x"], el["y"], el["x"] + el["w"], el["y"] + el["h"]], fill=el["color"])
        return
    if kind == "rect":
        d.rectangle([el["x"], el["y"], el["x"] + el["w"], el["y"] + el["h"]], fill=el["color"])
        if el["outline"] is not None:
            d.rectangle([el["x"], el["y"], el["x"] + el["w"], el["y"] + el["h"]], outline=el["outline"], width=el["width"])
        return
    if kind == "roundrect":
        d.rounded_rectangle([el["x"], el["y"], el["x"] + el["w"], el["y"] + el["h"]], el["radius"], fill=el["fill"])
        if el["outline"] is not None:
            d.rounded_rectangle([el["x"], el["y"], el["x"] + el["w"], el["y"] + el["h"]], el["radius"], outline=el["outline"], width=el["width"])
        return
    if kind == "circle":
        if el["color"] is not None:
            d.ellipse([el["cx"] - el["r"], el["cy"] - el["r"], el["cx"] + el["r"], el["cy"] + el["r"]], fill=el["color"])
        if el["outline"] is not None:
            d.ellipse([el["cx"] - el["r"], el["cy"] - el["r"], el["cx"] + el["r"], el["cy"] + el["r"]], outline=el["outline"], width=el["width"])
        return
    if kind == "line":
        d.line([el["x1"], el["y1"], el["x2"], el["y2"]], fill=el["color"], width=el["width"])
        return
    if kind == "rectframe":
        d.rectangle([el["x"], el["y"], el["x"] + el["w"], el["y"] + el["h"]], outline=el["color"], width=el["width"])
        return
    if kind == "scan":
        span = el["end"] - el["start"]
        if span <= 0:
            return
        pos = (t - el["start"]) / span
        x = int(el["x0"] + pos * (el["x1"] - el["x0"]))
        d.rectangle([x, el["y1"], x + 60, el["y2"]], fill=el["color"])
        return
    raise ValueError("unknown element kind %r" % kind)


def active_scene(t, scenes):
    for s in scenes:
        if t < s.end:
            return s
    return scenes[-1]


def render_frame(t, scenes):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    s = active_scene(t, scenes)
    for el in s.els:
        draw_element(img, d, el, t)
    return img


# --------------------------------------------------------------------------
# Contact sheet
# --------------------------------------------------------------------------

CONTACT_SHEET_PICKS = (60, 450, 1200, 1920)  # one frame per scene region


def make_contact_sheet(video_path, out_path, picks=CONTACT_SHEET_PICKS):
    """Tile a few sampled frames of the video into a single PNG."""
    expr = "+".join("eq(n,%d)" % n for n in picks)
    cmd = [
        "ffmpeg",
        "-y",
        "-loglevel",
        "error",
        "-i",
        video_path,
        "-vf",
        "select='%s',tile=2x2" % expr,
        "-frames:v",
        "1",
        out_path,
    ]
    subprocess.run(cmd, check=True)


# --------------------------------------------------------------------------
# Data loading
# --------------------------------------------------------------------------


def load_data():
    with open(DATA_PATH) as f:
        data = json.load(f)
    price = data["storyboard"]["scene3"]["hourlyPeriods"]
    cheapest = data["storyboard"]["scene3"]["cheapestHours"]
    computed = [p["hour"] for p in sorted(price, key=lambda p: p["priceIndex"])[:6]]
    if sorted(computed) != sorted(cheapest):
        raise SystemExit("cheapest hour mismatch: %r vs %r" % (computed, cheapest))
    return data, price, cheapest


def build_cheapest_idx(price, cheapest):
    index_by_hour = {p["hour"]: i for i, p in enumerate(price)}
    return [index_by_hour[hh] for hh in cheapest]


# --------------------------------------------------------------------------
# Audio (synthesized ambient pad; no licensed track is available offline)
# --------------------------------------------------------------------------


def generate_audio(path, duration=DURATION):
    cmd = [
        "ffmpeg",
        "-y",
        "-loglevel",
        "error",
        "-f",
        "lavfi",
        "-i",
        "aevalsrc=0.20*sin(2*PI*196*t)+0.15*sin(2*PI*294*t)+0.10*sin(2*PI*392*t):s=44100:d=%g" % duration,
        "-ac",
        "2",
        "-ar",
        "44100",
        path,
    ]
    subprocess.run(cmd, check=True)


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------


def main():
    max_frames = None
    if "--max-frames" in sys.argv:
        max_frames = int(sys.argv[sys.argv.index("--max-frames") + 1])

    data, price, cheapest = load_data()
    cheapest_idx = build_cheapest_idx(price, cheapest)
    scenes = build_scenes(price, cheapest, cheapest_idx)

    os.makedirs(OUT_DIR, exist_ok=True)

    total_frames = int(round(DURATION * FPS))
    if max_frames is not None:
        total_frames = min(total_frames, max_frames)

    audio_path = os.path.join(OUT_DIR, ".audio.tmp.wav")
    generate_audio(audio_path)

    out_path = os.path.join(OUT_DIR, "final.mp4")
    cmd = [
        "ffmpeg",
        "-y",
        "-loglevel",
        "error",
        "-f",
        "image2pipe",
        "-c:v",
        "png",
        "-framerate",
        str(FPS),
        "-i",
        "-",
        "-i",
        audio_path,
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-r",
        str(FPS),
        "-movflags",
        "+faststart",
        out_path,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)

    try:
        for n in range(total_frames):
            t = n / FPS
            img = render_frame(t, scenes)
            buf = io.BytesIO()
            img.save(buf, format="PNG")
            proc.stdin.write(buf.getvalue())
    finally:
        proc.stdin.close()
        proc.wait()

    # preview.mp4 (copy of the final render)
    subprocess.run(["cp", out_path, os.path.join(OUT_DIR, "preview.mp4")], check=True)

    # contact sheet
    make_contact_sheet(out_path, os.path.join(OUT_DIR, "contact-sheet.png"))

    if os.path.exists(audio_path):
        os.remove(audio_path)
    print("wrote %s (%d frames)" % (out_path, total_frames))


if __name__ == "__main__":
    main()
