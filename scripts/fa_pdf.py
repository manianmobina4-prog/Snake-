# -*- coding: utf-8 -*-
"""RTL (Persian) helpers for ReportLab: shaping, wrapping, tables, cards, chips."""

import os
import arabic_reshaper
from bidi.algorithm import get_display
from reportlab.lib.colors import Color, HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas as rl_canvas

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_DIR = os.path.join(ROOT, "assets", "fonts")

FONTS = {
    "R": "Vazirmatn-Regular.ttf",
    "M": "Vazirmatn-Medium.ttf",
    "B": "Vazirmatn-Bold.ttf",
    "L": "Vazirmatn-Light.ttf",
}

# ---------------------------------------------------------------- palette
NAVY = HexColor("#0E2233")
NAVY_SOFT = HexColor("#16324A")
TEAL = HexColor("#14B8A6")
TEAL_DARK = HexColor("#0B7F75")
TEAL_PALE = HexColor("#E4F7F4")
AMBER = HexColor("#F59E0B")
AMBER_PALE = HexColor("#FEF3DC")
GRAY = HexColor("#4A5A6A")
GRAY_SOFT = HexColor("#6B7C8C")
LIGHT = HexColor("#E3EAF1")
PAPER = HexColor("#F7FAFC")
WHITE = HexColor("#FFFFFF")
ROSE = HexColor("#E4574C")
ROSE_PALE = HexColor("#FDECEA")

_reshaper = None


def register_fonts():
    for key, fname in FONTS.items():
        pdfmetrics.registerFont(TTFont("Fa-" + key, os.path.join(FONT_DIR, fname)))
    global _reshaper
    cfg = arabic_reshaper.config_for_true_type_font(
        os.path.join(FONT_DIR, FONTS["R"]), arabic_reshaper.ENABLE_ALL_LIGATURES
    )
    _reshaper = arabic_reshaper.ArabicReshaper(configuration=cfg)


def fa(text):
    """Shape + bidi-reorder a Persian string into visual (LTR) order."""
    if text is None:
        return ""
    out = []
    for line in str(text).split("\n"):
        shaped = _reshaper.reshape(line)
        out.append(get_display(shaped, base_dir="R"))
    return "\n".join(out)


def fnt(weight, size):
    return "Fa-" + weight, size


def sw(text, weight="R", size=10):
    """Visual width of (already logical) text."""
    return pdfmetrics.stringWidth(fa(text), "Fa-" + weight, size)


def wrap(text, weight="R", size=10, maxw=100):
    """Greedy word wrap for one logical paragraph. Returns logical lines."""
    lines = []
    for paragraph in str(text).split("\n"):
        words = paragraph.split(" ")
        cur = ""
        for w in words:
            trial = (cur + " " + w).strip()
            if sw(trial, weight, size) <= maxw or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


def txt(c, x_right, y, text, weight="R", size=10, color=NAVY, align="right", maxw=None):
    """Draw one line. align: right | center | left (relative to x_right/x position)."""
    c.setFillColor(color)
    c.setFont("Fa-" + weight, size)
    if align == "right":
        c.drawRightString(x_right, y, fa(text))
    elif align == "center":
        c.drawCentredString(x_right, y, fa(text))
    else:
        c.drawString(x_right, y, fa(text))


def para(c, text, x_right, y_top, maxw, weight="R", size=9.2, leading=13.4,
         color=GRAY, align="right", first_baseline=None):
    """Draw a wrapped paragraph from y_top (top edge). Returns y of last baseline."""
    lines = wrap(text, weight, size, maxw)
    y = y_top - (first_baseline if first_baseline is not None else size * 0.98)
    for line in lines:
        tx = x_right if align == "right" else x_right
        txt(c, tx, y, line, weight, size, color, align)
        y -= leading
    return y + leading


def para_height(text, weight="R", size=9.2, leading=13.4, maxw=100):
    return len(wrap(text, weight, size, maxw)) * leading


def bullet_list(c, items, x_right, y_top, maxw, weight="R", size=9.0, leading=13.0,
                color=GRAY, dot=TEAL, gap=3.0, indent=11):
    """RTL bullets: dot on the right, text right-aligned. Returns last baseline."""
    y = y_top - size * 0.98
    for item in items:
        c.setFillColor(dot)
        c.circle(x_right - 3.2, y + size * 0.30, 1.75, stroke=0, fill=1)
        lines = wrap(item, weight, size, maxw - indent)
        for i, line in enumerate(lines):
            txt(c, x_right - indent, y, line, weight, size, color)
            if i < len(lines) - 1:
                y -= leading
        y -= leading + gap
    return y + leading


def rrect(c, x, y, w, h, r=10, fill=WHITE, stroke=None, swidth=0.8, shadow=False,
          shadow_alpha=0.05):
    if shadow:
        c.saveState()
        c.setFillColor(Color(0.08, 0.16, 0.24, alpha=shadow_alpha))
        c.roundRect(x + 1.6, y - 2.2, w, h, r, stroke=0, fill=1)
        c.restoreState()
    c.saveState()
    if fill is None:
        c.setFillColor(Color(1, 1, 1, alpha=0))
        c.setStrokeColor(stroke or LIGHT)
        c.setLineWidth(swidth)
        c.roundRect(x, y, w, h, r, stroke=1, fill=0)
    else:
        c.setFillColor(fill)
        if stroke is not None:
            c.setStrokeColor(stroke)
            c.setLineWidth(swidth)
            c.roundRect(x, y, w, h, r, stroke=1, fill=1)
        else:
            c.roundRect(x, y, w, h, r, stroke=0, fill=1)
    c.restoreState()


def chip(c, x_right, y, text, weight="M", size=7.6, fg=TEAL_DARK, bg=TEAL_PALE,
         padx=6.0, h=14.0, stroke=None):
    w = sw(text, weight, size) + padx * 2
    rrect(c, x_right - w, y, w, h, r=h / 2.0, fill=bg, stroke=stroke, swidth=0.6)
    txt(c, x_right - padx, y + (h - size) / 2.0 + 1.4, text, weight, size, fg)
    return w


def check_icon(c, x, y, color=TEAL, size=9.0, lw=1.35):
    c.saveState()
    c.setStrokeColor(color)
    c.setLineWidth(lw)
    c.setLineCap(1)
    c.setLineJoin(1)
    p = c.beginPath()
    p.moveTo(x - size * 0.42, y + size * 0.02)
    p.lineTo(x - size * 0.10, y - size * 0.30)
    p.lineTo(x + size * 0.44, y + size * 0.40)
    c.drawPath(p, stroke=1, fill=0)
    c.restoreState()


def shield(c, cx, cy, w, h, fill=TEAL, stroke=None, lw=1.0, inner=None):
    """A shield glyph centred at (cx, cy)."""
    c.saveState()
    pw = w / 2.0
    hw = h / 2.0
    p = c.beginPath()
    p.moveTo(cx - pw, cy + hw * 0.62)
    p.curveTo(cx - pw, cy + hw, cx - pw * 0.55, cy + hw * 0.94, cx, cy + hw)
    p.curveTo(cx + pw * 0.55, cy + hw * 0.94, cx + pw, cy + hw, cx + pw, cy + hw * 0.62)
    p.curveTo(cx + pw, cy - hw * 0.10, cx + pw * 0.52, cy - hw * 0.62, cx, cy - hw)
    p.curveTo(cx - pw * 0.52, cy - hw * 0.62, cx - pw, cy - hw * 0.10, cx - pw, cy + hw * 0.62)
    p.close()
    if fill is not None:
        c.setFillColor(fill)
        c.drawPath(p, stroke=0, fill=1)
    if stroke is not None:
        c.setStrokeColor(stroke)
        c.setLineWidth(lw)
        c.drawPath(p, stroke=1, fill=0)
    if inner is not None:
        c.setFillColor(inner)
        # keyhole
        r = w * 0.10
        c.circle(cx, cy + h * 0.10, r, stroke=0, fill=1)
        pk = c.beginPath()
        pk.moveTo(cx - r * 0.55, cy + h * 0.10 - r * 0.2)
        pk.lineTo(cx + r * 0.55, cy + h * 0.10 - r * 0.2)
        pk.lineTo(cx + r * 0.30, cy - h * 0.16)
        pk.lineTo(cx - r * 0.30, cy - h * 0.16)
        pk.close()
        c.drawPath(pk, stroke=0, fill=1)
    c.restoreState()


def seal(c, cx, cy, r=42, ring=TEAL, face=WHITE, edge=LIGHT, label=None,
         label_color=GRAY_SOFT, label_size=6.4):
    """Symbolic security seal: dashed ring + shield + optional caption."""
    c.saveState()
    c.setFillColor(face)
    c.setStrokeColor(edge)
    c.setLineWidth(0.9)
    c.circle(cx, cy, r, stroke=1, fill=1)
    c.setStrokeColor(ring)
    c.setLineWidth(1.0)
    c.setDash(3, 2.6)
    c.circle(cx, cy, r - 5.2, stroke=1, fill=0)
    c.setDash()
    c.restoreState()
    shield(c, cx, cy + (2 if label else 0), r * 0.66, r * 0.80, fill=TEAL, inner=WHITE)
    if label:
        txt(c, cx, cy - r * 0.50, label, "M", label_size, label_color, align="center")


def fa_digits(s):
    table = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
    return str(s).translate(table)


def _row_heights(widths, rows, header, size, leading, pad_x, pad_y):
    heights = []
    for ri, row in enumerate(rows):
        hmax = 0
        is_head = header and ri == 0
        for ci, cell in enumerate(row):
            w = widths[ci] - pad_x * 2
            if isinstance(cell, tuple) and cell[0] == "chip":
                hmax = max(hmax, 15.0)
                continue
            if isinstance(cell, tuple) and cell[0] == "rich":
                _, main, sub = cell
                h = len(wrap(main, "M", size, w)) * leading
                if sub:
                    h += len(wrap(sub, "R", size - 0.9, w)) * (leading - 1.4)
                hmax = max(hmax, h)
                continue
            weight = "M" if is_head else "R"
            hmax = max(hmax, len(wrap(str(cell), weight, size, w)) * leading)
        heights.append(hmax + pad_y * 2)
    return heights


def table_height(widths, rows, header=True, size=8.3, leading=12.0, pad_x=7.0, pad_y=7.0):
    return sum(_row_heights(widths, rows, header, size, leading, pad_x, pad_y))


def _head_band(c, x, y_top, w, h, r, color):
    """Rounded-top, square-bottom header band."""
    c.saveState()
    c.setFillColor(color)
    p = c.beginPath()
    p.moveTo(x, y_top - h)
    p.lineTo(x, y_top - r)
    p.curveTo(x, y_top, x, y_top, x + r, y_top)
    p.lineTo(x + w - r, y_top)
    p.curveTo(x + w, y_top, x + w, y_top, x + w, y_top - r)
    p.lineTo(x + w, y_top - h)
    p.close()
    c.drawPath(p, stroke=0, fill=1)
    c.restoreState()


def table(c, x_right, y_top, widths, rows, header=True, size=8.3, leading=12.0,
          pad_x=7.0, pad_y=7.0, head_bg=NAVY, head_fg=WHITE, zebra=HexColor("#F4F8FA"),
          line=LIGHT, body_fg=GRAY, radius=8, shadow=True):
    """RTL table. widths are given right-to-left. Cell may be:
    str | ('chip', label, fg, bg) | ('rich', main, sub).
    Returns bottom y."""
    total_w = sum(widths)
    heights = _row_heights(widths, rows, header, size, leading, pad_x, pad_y)
    total_h = sum(heights)

    rrect(c, x_right - total_w, y_top - total_h, total_w, total_h, r=radius,
          fill=WHITE, stroke=line, swidth=0.8, shadow=shadow)

    y = y_top
    for ri, row in enumerate(rows):
        h = heights[ri]
        is_head = header and ri == 0
        if is_head:
            _head_band(c, x_right - total_w, y, total_w, h, radius, head_bg)
        elif zebra is not None and (ri % 2 == 1):
            c.setFillColor(zebra)
            c.rect(x_right - total_w, y - h, total_w, h, stroke=0, fill=1)
        if ri > 0:
            c.setStrokeColor(line)
            c.setLineWidth(0.7)
            c.line(x_right - total_w + 1, y, x_right - 1, y)
        x = x_right
        for ci, cell in enumerate(row):
            w = widths[ci]
            base_y = y - pad_y - size * 0.95
            if isinstance(cell, tuple) and cell[0] == "chip":
                _, label, fg, bg = cell
                cw = sw(label, "M", size - 0.4) + 12
                chip(c, x - (w + cw) / 2.0, y - h / 2.0 - 7.0, label, "M", size - 0.4, fg, bg,
                     padx=6, h=14)
            elif isinstance(cell, tuple) and cell[0] == "rich":
                _, main, sub = cell
                yy = base_y
                for ln in wrap(main, "M", size, w - pad_x * 2):
                    txt(c, x - pad_x, yy, ln, "M", size, head_fg if is_head else NAVY)
                    yy -= leading
                if sub:
                    for ln in wrap(sub, "R", size - 0.9, w - pad_x * 2):
                        txt(c, x - pad_x, yy - 0.6, ln, "R", size - 0.9, GRAY_SOFT)
                        yy -= leading - 1.4
            else:
                weight = "M" if is_head else "R"
                color = head_fg if is_head else body_fg
                yy = base_y
                for ln in wrap(str(cell), weight, size, w - pad_x * 2):
                    if is_head:
                        txt(c, x - w / 2.0, yy, ln, weight, size, color, align="center")
                    else:
                        txt(c, x - pad_x, yy, ln, weight, size, color)
                    yy -= leading
            x -= w
        y -= h
    return y
