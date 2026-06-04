#!/usr/bin/env python3
"""Draw original FSW tool-tilt schematic panels (d)-(g).

The output is an editable SVG intended for manuscript figures.  It redraws the
ideas described in the prompt without tracing or copying the reference image.
"""

from __future__ import annotations

import argparse
import html
import math
import shutil
import subprocess
import time
from pathlib import Path
from typing import Sequence


WIDTH = 1680
HEIGHT = 520

INK = "#2b2b2b"
MUTED = "#6f7782"
RED = "#d33f3f"
BLUE = "#4f78b7"
PLATE_TOP = "#efe7c9"
PLATE_SIDE = "#d9cfae"
PLATE_EDGE = "#8e8468"
TOOL = "#c7ccd1"
TOOL_DARK = "#737b84"
PIN = "#a9afb6"


class SVG:
    def __init__(self, width: int, height: int) -> None:
        self.width = width
        self.height = height
        self.items: list[str] = []

    def add(self, raw: str) -> None:
        self.items.append(raw)

    def line(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        *,
        stroke: str = INK,
        width: float = 2,
        dash: str | None = None,
        marker_end: bool = False,
        marker_start: bool = False,
        opacity: float | None = None,
    ) -> None:
        attrs = [
            f'x1="{x1:.2f}"',
            f'y1="{y1:.2f}"',
            f'x2="{x2:.2f}"',
            f'y2="{y2:.2f}"',
            f'stroke="{stroke}"',
            f'stroke-width="{width}"',
            'fill="none"',
            'stroke-linecap="round"',
        ]
        if dash:
            attrs.append(f'stroke-dasharray="{dash}"')
        if marker_end:
            attrs.append('marker-end="url(#arrow)"')
        if marker_start:
            attrs.append('marker-start="url(#arrow-start)"')
        if opacity is not None:
            attrs.append(f'opacity="{opacity:.2f}"')
        self.add(f"<line {' '.join(attrs)} />")

    def poly(
        self,
        points: Sequence[tuple[float, float]],
        *,
        fill: str = "none",
        stroke: str = INK,
        width: float = 2,
        opacity: float | None = None,
    ) -> None:
        pts = " ".join(f"{x:.2f},{y:.2f}" for x, y in points)
        attrs = [
            f'points="{pts}"',
            f'fill="{fill}"',
            f'stroke="{stroke}"',
            f'stroke-width="{width}"',
            'stroke-linejoin="round"',
        ]
        if opacity is not None:
            attrs.append(f'opacity="{opacity:.2f}"')
        self.add(f"<polygon {' '.join(attrs)} />")

    def rect(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        *,
        fill: str = "none",
        stroke: str = INK,
        width: float = 2,
    ) -> None:
        self.add(
            f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{width}" />'
        )

    def ellipse(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        *,
        fill: str = "none",
        stroke: str = INK,
        width: float = 2,
        rotate: float = 0,
        opacity: float | None = None,
    ) -> None:
        attrs = [
            f'cx="{cx:.2f}"',
            f'cy="{cy:.2f}"',
            f'rx="{rx:.2f}"',
            f'ry="{ry:.2f}"',
            f'fill="{fill}"',
            f'stroke="{stroke}"',
            f'stroke-width="{width}"',
        ]
        if rotate:
            attrs.append(f'transform="rotate({rotate:.2f} {cx:.2f} {cy:.2f})"')
        if opacity is not None:
            attrs.append(f'opacity="{opacity:.2f}"')
        self.add(f"<ellipse {' '.join(attrs)} />")

    def path(
        self,
        d: str,
        *,
        fill: str = "none",
        stroke: str = INK,
        width: float = 2,
        dash: str | None = None,
        marker_end: bool = False,
        opacity: float | None = None,
    ) -> None:
        attrs = [
            f'd="{d}"',
            f'fill="{fill}"',
            f'stroke="{stroke}"',
            f'stroke-width="{width}"',
            'stroke-linecap="round"',
            'stroke-linejoin="round"',
        ]
        if dash:
            attrs.append(f'stroke-dasharray="{dash}"')
        if marker_end:
            attrs.append('marker-end="url(#arrow)"')
        if opacity is not None:
            attrs.append(f'opacity="{opacity:.2f}"')
        self.add(f"<path {' '.join(attrs)} />")

    def text(
        self,
        x: float,
        y: float,
        value: str,
        *,
        size: int = 20,
        weight: str = "400",
        fill: str = INK,
        anchor: str = "middle",
        rotate: float | None = None,
        italic: bool = False,
    ) -> None:
        style = "font-family:Arial, Helvetica, sans-serif"
        if italic:
            style += ";font-style:italic"
        attrs = [
            f'x="{x:.2f}"',
            f'y="{y:.2f}"',
            f'font-size="{size}"',
            f'font-weight="{weight}"',
            f'fill="{fill}"',
            f'text-anchor="{anchor}"',
            f'style="{style}"',
        ]
        if rotate is not None:
            attrs.append(f'transform="rotate({rotate:.2f} {x:.2f} {y:.2f})"')
        self.add(f"<text {' '.join(attrs)}>{html.escape(value)}</text>")

    def circle(
        self,
        cx: float,
        cy: float,
        r: float,
        *,
        fill: str = "none",
        stroke: str = INK,
        width: float = 2,
    ) -> None:
        self.add(
            f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{width}" />'
        )

    def write(self, path: Path) -> None:
        defs = """
<defs>
  <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5"
          markerWidth="7" markerHeight="7" orient="auto-start-reverse">
    <path d="M 0 0 L 10 5 L 0 10 z" fill="#2b2b2b"/>
  </marker>
  <marker id="arrow-start" viewBox="0 0 10 10" refX="2" refY="5"
          markerWidth="7" markerHeight="7" orient="auto-start-reverse">
    <path d="M 10 0 L 0 5 L 10 10 z" fill="#2b2b2b"/>
  </marker>
  <linearGradient id="toolGradient" x1="0%" y1="0%" x2="100%" y2="0%">
    <stop offset="0%" stop-color="#8f969e"/>
    <stop offset="38%" stop-color="#e3e6e8"/>
    <stop offset="65%" stop-color="#b7bdc3"/>
    <stop offset="100%" stop-color="#6f7782"/>
  </linearGradient>
  <linearGradient id="plateGradient" x1="0%" y1="0%" x2="100%" y2="0%">
    <stop offset="0%" stop-color="#f5efdb"/>
    <stop offset="100%" stop-color="#e0d6b9"/>
  </linearGradient>
</defs>
"""
        body = "\n".join(self.items)
        path.write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.width}" '
            f'height="{self.height}" viewBox="0 0 {self.width} {self.height}">\n'
            f"{defs}\n"
            '<rect x="0" y="0" width="100%" height="100%" fill="white"/>\n'
            f"{body}\n"
            "</svg>\n",
            encoding="utf-8",
        )


def add_panel_label(svg: SVG, x: float, letter: str, title: str) -> None:
    svg.text(x + 18, 35, f"({letter})", size=24, weight="700", anchor="start")
    svg.text(x + 200, 35, title, size=17, fill=MUTED)


def add_coordinate_axes(svg: SVG, ox: float, oy: float, scale: float = 1.0) -> None:
    svg.line(ox, oy, ox + 58 * scale, oy, marker_end=True, width=2)
    svg.text(ox + 72 * scale, oy + 6, "WD", size=15, anchor="start")
    svg.line(ox, oy, ox, oy - 58 * scale, marker_end=True, width=2)
    svg.text(ox + 3, oy - 66 * scale, "ND", size=15, anchor="start")
    svg.line(ox, oy, ox - 42 * scale, oy + 34 * scale, marker_end=True, width=2)
    svg.text(ox - 54 * scale, oy + 48 * scale, "TD", size=15, anchor="middle")


def draw_plate_3d(svg: SVG, x: float, y: float) -> dict[str, tuple[float, float]]:
    top = [(x + 68, y + 330), (x + 302, y + 330), (x + 358, y + 292), (x + 124, y + 292)]
    front = [(x + 68, y + 330), (x + 302, y + 330), (x + 302, y + 358), (x + 68, y + 358)]
    side = [(x + 302, y + 330), (x + 358, y + 292), (x + 358, y + 320), (x + 302, y + 358)]
    svg.poly(front, fill=PLATE_SIDE, stroke=PLATE_EDGE, width=1.4)
    svg.poly(side, fill="#cabf9f", stroke=PLATE_EDGE, width=1.4)
    svg.poly(top, fill="url(#plateGradient)", stroke=PLATE_EDGE, width=1.7)
    svg.line(x + 188, y + 296, x + 245, y + 331, stroke="#b8ac8e", width=1.4, dash="5 5")
    svg.line(x + 128, y + 326, x + 184, y + 292, stroke="#b8ac8e", width=1.4, dash="5 5")
    svg.text(x + 142, y + 317, "RS", size=18, fill="#6e6653")
    svg.text(x + 273, y + 316, "AS", size=18, fill="#6e6653")
    return {"surface": (x + 205, y + 292), "origin": (x + 286, y + 395)}


def unit(dx: float, dy: float) -> tuple[float, float]:
    length = math.hypot(dx, dy)
    return dx / length, dy / length


def rotated_rect_points(
    bottom: tuple[float, float],
    top: tuple[float, float],
    lower_width: float,
    upper_width: float,
) -> list[tuple[float, float]]:
    dx, dy = unit(top[0] - bottom[0], top[1] - bottom[1])
    px, py = -dy, dx
    return [
        (bottom[0] + px * lower_width / 2, bottom[1] + py * lower_width / 2),
        (top[0] + px * upper_width / 2, top[1] + py * upper_width / 2),
        (top[0] - px * upper_width / 2, top[1] - py * upper_width / 2),
        (bottom[0] - px * lower_width / 2, bottom[1] - py * lower_width / 2),
    ]


def draw_tool(
    svg: SVG,
    contact: tuple[float, float],
    top: tuple[float, float],
    *,
    pin_len: float = 32,
    label_axis: bool = True,
) -> None:
    dx, dy = unit(top[0] - contact[0], top[1] - contact[1])
    px, py = -dy, dx
    lower = (contact[0] + dx * 18, contact[1] + dy * 18)
    body = rotated_rect_points(lower, top, 42, 56)
    svg.poly(body, fill="url(#toolGradient)", stroke=TOOL_DARK, width=1.8)
    svg.ellipse(top[0], top[1], 28, 7.5, fill="#d5d9dd", stroke=TOOL_DARK, width=1.4, rotate=math.degrees(math.atan2(dy, dx)) + 90)
    shoulder_center = (contact[0] + dx * 8, contact[1] + dy * 8)
    svg.ellipse(
        shoulder_center[0],
        shoulder_center[1],
        35,
        10,
        fill="#b9c0c6",
        stroke=TOOL_DARK,
        width=1.5,
        rotate=math.degrees(math.atan2(dy, dx)) + 90,
    )
    pin_bottom = (contact[0] - dx * pin_len, contact[1] - dy * pin_len)
    pin = rotated_rect_points(pin_bottom, contact, 15, 20)
    svg.poly(pin, fill=PIN, stroke=TOOL_DARK, width=1.2)
    svg.line(contact[0], contact[1], top[0], top[1], stroke=RED, width=2.1)
    if label_axis:
        svg.text(top[0] + px * 32, top[1] + py * 18, "spindle axis", size=14, fill=RED, rotate=math.degrees(math.atan2(dy, dx)))


def add_angle_arc(
    svg: SVG,
    cx: float,
    cy: float,
    r: float,
    start_deg: float,
    end_deg: float,
    label: str,
    label_offset: tuple[float, float],
    *,
    color: str = RED,
) -> None:
    start = math.radians(start_deg)
    end = math.radians(end_deg)
    x1 = cx + r * math.cos(start)
    y1 = cy + r * math.sin(start)
    x2 = cx + r * math.cos(end)
    y2 = cy + r * math.sin(end)
    large = 1 if abs(end_deg - start_deg) > 180 else 0
    sweep = 1 if end_deg > start_deg else 0
    svg.path(f"M {x1:.2f} {y1:.2f} A {r:.2f} {r:.2f} 0 {large} {sweep} {x2:.2f} {y2:.2f}", stroke=color, width=2.2)
    svg.text(cx + label_offset[0], cy + label_offset[1], label, size=24, fill=color, italic=True)


def rotation_arrow(svg: SVG, cx: float, cy: float, r: float) -> None:
    d = (
        f"M {cx - r:.2f} {cy:.2f} "
        f"C {cx - r:.2f} {cy - r * 0.9:.2f}, {cx + r:.2f} {cy - r * 0.9:.2f}, {cx + r:.2f} {cy:.2f}"
    )
    svg.path(d, stroke=RED, width=2, marker_end=True)
    svg.text(cx, cy - r - 13, "rotation", size=13, fill=RED)


def draw_panel_d(svg: SVG, x: float) -> None:
    y = 50
    add_panel_label(svg, x, "d", "conventional axial tilt")
    pts = draw_plate_3d(svg, x, y)
    contact = pts["surface"]
    top = (x + 154, y + 142)
    normal_top = (contact[0], y + 120)
    svg.line(contact[0], contact[1], normal_top[0], normal_top[1], stroke=MUTED, width=1.8, dash="6 6")
    draw_tool(svg, contact, top, label_axis=False)
    svg.line(top[0], top[1], normal_top[0], normal_top[1], stroke=RED, width=1.5, opacity=0.75)
    svg.line(top[0], top[1], x + 86, y + 300, stroke=RED, width=1.3, opacity=0.55)
    svg.line(normal_top[0], normal_top[1], x + 86, y + 300, stroke=RED, width=1.3, opacity=0.55)
    svg.line(x + 86, y + 300, contact[0], contact[1], stroke=RED, width=1.3, opacity=0.55)
    add_angle_arc(svg, contact[0], contact[1], 52, -117, -90, "β", (-45, -54))
    add_coordinate_axes(svg, pts["origin"][0], pts["origin"][1], 0.82)


def draw_panel_e(svg: SVG, x: float) -> None:
    y = 50
    add_panel_label(svg, x, "e", "side view: β tilt")
    svg.rect(x + 70, y + 315, 250, 34, fill=PLATE_SIDE, stroke=PLATE_EDGE, width=1.5)
    svg.line(x + 70, y + 315, x + 320, y + 315, stroke=PLATE_EDGE, width=2)
    contact = (x + 205, y + 315)
    top = (x + 162, y + 122)
    normal_top = (contact[0], y + 112)
    svg.line(contact[0], contact[1], normal_top[0], normal_top[1], stroke=MUTED, width=1.8, dash="6 6")
    draw_tool(svg, contact, top, pin_len=45, label_axis=False)
    svg.line(x + 210, y + 212, x + 268, y + 212, stroke="#7a7f84", width=1.8, marker_end=True)
    svg.text(x + 281, y + 218, "WD", size=16, anchor="start")
    svg.line(x + 210, y + 212, x + 210, y + 158, stroke="#7a7f84", width=1.8, marker_end=True)
    svg.text(x + 218, y + 155, "ND", size=16, anchor="start")
    add_angle_arc(svg, contact[0], contact[1], 64, -103, -90, "β", (-32, -82))
    rotation_arrow(svg, x + 164, y + 88, 30)
    svg.text(x + 115, y + 379, "workpiece cross-section", size=14, fill=MUTED, anchor="start")
    svg.text(x + 204, y + 438, "axial tilt is in the WD-ND plane", size=16, fill=MUTED)
    svg.line(x + 120, y + 335, x + 165, y + 335, stroke=BLUE, width=2.5, marker_end=True)
    svg.text(x + 142, y + 361, "RS", size=15, fill=BLUE)
    svg.line(x + 270, y + 335, x + 225, y + 335, stroke=BLUE, width=2.5, marker_end=True)
    svg.text(x + 250, y + 361, "AS", size=15, fill=BLUE)


def draw_panel_f(svg: SVG, x: float) -> None:
    y = 50
    add_panel_label(svg, x, "f", "additional tilt toward AS")
    pts = draw_plate_3d(svg, x, y)
    contact = pts["surface"]
    top = (x + 142, y + 130)
    normal_top = (contact[0], y + 116)
    projection = (x + 156, y + 304)
    svg.line(contact[0], contact[1], normal_top[0], normal_top[1], stroke=MUTED, width=1.8, dash="6 6")
    draw_tool(svg, contact, top, label_axis=False)
    svg.line(normal_top[0], normal_top[1], top[0], top[1], stroke=RED, width=1.5, opacity=0.75)
    svg.line(top[0], top[1], projection[0], projection[1], stroke=RED, width=1.2, opacity=0.55)
    svg.line(projection[0], projection[1], contact[0], contact[1], stroke=RED, width=1.2, opacity=0.55)
    svg.line(projection[0], projection[1], normal_top[0], normal_top[1], stroke=RED, width=1.2, opacity=0.55)
    svg.line(contact[0], contact[1], x + 270, y + 276, stroke=RED, width=2, marker_end=True)
    svg.text(x + 287, y + 276, "toward AS", size=15, fill=RED, anchor="start")
    add_angle_arc(svg, contact[0], contact[1], 56, -111, -90, "φ", (-42, -62))
    svg.text(x + 232, y + 196, "β retained", size=14, fill=MUTED, anchor="start")
    svg.line(x + 230, y + 202, x + 206, y + 243, stroke=MUTED, width=1.2, dash="4 4")
    add_coordinate_axes(svg, pts["origin"][0], pts["origin"][1], 0.82)


def draw_panel_g(svg: SVG, x: float) -> None:
    y = 50
    add_panel_label(svg, x, "g", "TD-ND view: α tilt")
    svg.rect(x + 82, y + 315, 250, 34, fill=PLATE_SIDE, stroke=PLATE_EDGE, width=1.5)
    svg.line(x + 82, y + 315, x + 332, y + 315, stroke=PLATE_EDGE, width=2)
    svg.line(x + 155, y + 315, x + 155, y + 350, stroke="#b3a88a", width=1.2, dash="4 4")
    svg.line(x + 260, y + 315, x + 260, y + 350, stroke="#b3a88a", width=1.2, dash="4 4")
    svg.text(x + 122, y + 369, "RS", size=16, fill="#6e6653")
    svg.text(x + 294, y + 369, "AS", size=16, fill="#6e6653")
    contact = (x + 207, y + 315)
    top = (x + 169, y + 124)
    normal_top = (contact[0], y + 112)
    svg.line(contact[0], contact[1], normal_top[0], normal_top[1], stroke=MUTED, width=1.8, dash="6 6")
    draw_tool(svg, contact, top, pin_len=45, label_axis=False)
    add_angle_arc(svg, contact[0], contact[1], 62, -101, -90, "α", (-36, -83))
    add_angle_arc(svg, contact[0] + 18, contact[1] - 3, 90, -114, -90, "φ", (-56, -112), color="#9a3bc7")
    rotation_arrow(svg, x + 170, y + 90, 30)
    svg.line(x + 292, y + 247, x + 292, y + 195, stroke="#7a7f84", width=1.8, marker_end=True)
    svg.text(x + 300, y + 194, "ND", size=16, anchor="start")
    svg.line(x + 292, y + 247, x + 348, y + 247, stroke="#7a7f84", width=1.8, marker_end=True)
    svg.text(x + 355, y + 253, "TD", size=16, anchor="start")
    svg.line(x + 250, y + 286, x + 288, y + 286, stroke=RED, width=2.2, marker_end=True)
    svg.text(x + 292, y + 291, "AS", size=15, fill=RED, anchor="start")
    svg.text(x + 207, y + 438, "α: transverse tilt; φ: composite tilt", size=16, fill=MUTED)


def draw_figure() -> SVG:
    svg = SVG(WIDTH, HEIGHT)
    for x in (410, 820, 1230):
        svg.line(x, 26, x, HEIGHT - 30, stroke="#e8e8e8", width=1)
    draw_panel_d(svg, 20)
    draw_panel_e(svg, 430)
    draw_panel_f(svg, 840)
    draw_panel_g(svg, 1250)
    svg.text(
        WIDTH / 2,
        HEIGHT - 18,
        "Original schematic of conventional axial tilt and AS-oriented composite tilt in friction stir welding.",
        size=17,
        fill=MUTED,
    )
    return svg


def try_export_png(svg_path: Path, png_path: Path) -> bool:
    try:
        import cairosvg  # type: ignore
    except Exception:
        pass
    else:
        cairosvg.svg2png(url=str(svg_path), write_to=str(png_path), output_width=WIDTH * 2)
        return True

    chrome = (
        shutil.which("google-chrome")
        or shutil.which("chromium")
        or shutil.which("chromium-browser")
    )
    if chrome is None:
        return False

    profile_dir = png_path.parent / ".chrome-profile"
    cmd = [
        chrome,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        f"--user-data-dir={profile_dir}",
        f"--screenshot={png_path}",
        f"--window-size={WIDTH},{HEIGHT}",
        svg_path.resolve().as_uri(),
    ]
    proc = None
    try:
        proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            if png_path.exists() and png_path.stat().st_size > 0:
                proc.terminate()
                try:
                    proc.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait(timeout=3)
                return True
            if proc.poll() is not None:
                return png_path.exists() and png_path.stat().st_size > 0
            time.sleep(0.2)
        proc.terminate()
        try:
            proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=3)
        return png_path.exists() and png_path.stat().st_size > 0
    except (subprocess.SubprocessError, OSError):
        if proc is not None and proc.poll() is None:
            proc.kill()
        return False
    finally:
        shutil.rmtree(profile_dir, ignore_errors=True)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--outdir",
        type=Path,
        default=Path("figures"),
        help="Directory for generated figure assets.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    args.outdir.mkdir(parents=True, exist_ok=True)
    svg_path = args.outdir / "fsw_tool_tilt_d_g.svg"
    png_path = args.outdir / "fsw_tool_tilt_d_g.png"
    draw_figure().write(svg_path)
    exported_png = try_export_png(svg_path, png_path)
    print(f"Wrote {svg_path}")
    if exported_png:
        print(f"Wrote {png_path}")
    else:
        print("PNG export skipped because neither CairoSVG nor Chrome is available.")


if __name__ == "__main__":
    main()
