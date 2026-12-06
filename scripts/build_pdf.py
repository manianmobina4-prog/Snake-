# -*- coding: utf-8 -*-
"""
Symbolic security document (Persian, RTL) for a peer-to-peer item-lending platform.

Generates:  docs/amanat-secure-cia-access-control.pdf

Run:  .venv-pdf/bin/python scripts/build_pdf.py
"""

import os
import sys
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import Color, HexColor
from reportlab.pdfgen import canvas as rl_canvas
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fa_pdf import (register_fonts, fa, sw, wrap, txt, para, para_height, bullet_list,
                    rrect, chip, check_icon, shield, seal, fa_digits, table, table_height,
                    NAVY, NAVY_SOFT, TEAL, TEAL_DARK, TEAL_PALE, AMBER, AMBER_PALE,
                    GRAY, GRAY_SOFT, LIGHT, PAPER, WHITE, ROSE, ROSE_PALE)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "docs")
IMG = os.path.join(ROOT, "assets", "img")
OUT = os.path.join(OUT_DIR, "amanat-secure-cia-access-control.pdf")

PAGE_W, PAGE_H = A4
M = 16 * mm             # page margin
CW = PAGE_W - 2 * M     # content width
TOTAL_PAGES = 5
BRAND = "امانت‌سپاری"
DOC_TAG = "سند نمادین امنیت"
BOTTOM = M + 15 * mm    # lowest usable baseline (above footer)


# ---------------------------------------------------------------- helpers
def img_h(path, w):
    with Image.open(path) as im:
        iw, ih = im.size
    return w * ih / iw


def draw_image(c, path, cx, top_y, target_w):
    h = img_h(path, target_w)
    x = cx - target_w / 2.0
    y = top_y - h
    c.drawImage(path, x, y, width=target_w, height=h, mask="auto")
    return y, h


def spread(free, n, lo, hi):
    """Gap size that distributes `free` points over n gaps, clamped."""
    if n <= 0:
        return lo
    g = free / float(n)
    return max(lo, min(hi, g))


def page_header(c, kicker, title, lead=None):
    c.setFillColor(WHITE)
    c.rect(0, 0, PAGE_W, PAGE_H, stroke=0, fill=1)
    c.setFillColor(NAVY)
    c.rect(0, PAGE_H - 4.6, PAGE_W * 0.62, 4.6, stroke=0, fill=1)
    c.setFillColor(TEAL)
    c.rect(PAGE_W * 0.62, PAGE_H - 4.6, PAGE_W * 0.38, 4.6, stroke=0, fill=1)

    y = PAGE_H - M - 2
    chip(c, PAGE_W - M, y - 4, kicker, "M", 7.6, TEAL_DARK, TEAL_PALE)
    shield(c, M + 4.5, y + 1.6, 10, 12, fill=TEAL, inner=WHITE)
    txt(c, M + 13, y, BRAND, "B", 8.0, GRAY_SOFT, align="left")

    y -= 26
    txt(c, PAGE_W - M, y, title, "B", 20.5, NAVY)
    c.setFillColor(TEAL)
    c.roundRect(PAGE_W - M - 40, y - 9, 40, 2.6, 1.3, stroke=0, fill=1)

    if lead:
        y -= 19
        y = para(c, lead, PAGE_W - M, y, CW, "R", 8.9, 13.6, GRAY)
        return y - 4
    return y - 12


def footer(c, page_no):
    c.setStrokeColor(LIGHT)
    c.setLineWidth(0.8)
    c.line(M, M - 3, PAGE_W - M, M - 3)
    shield(c, M + 3.6, M - 11, 8, 10, fill=TEAL, inner=WHITE)
    txt(c, PAGE_W - M, M - 13,
        "%s  ·  امنیت اطلاعات و کنترل دسترسی  ·  %s" % (BRAND, DOC_TAG), "R", 7.0, GRAY_SOFT)
    txt(c, M + 9, M - 13,
        "صفحهٔ %s از %s" % (fa_digits(page_no), fa_digits(TOTAL_PAGES)), "R", 7.0,
        GRAY_SOFT, align="left")


def subhead(c, y, text, accent=NAVY, bar=TEAL):
    """RTL sub-heading with a small bar at the right. Returns y for the content."""
    txt(c, PAGE_W - M, y, text, "B", 11.2, accent)
    c.setFillColor(bar)
    c.roundRect(PAGE_W - M - 26, y - 8.6, 26, 2.4, 1.2, stroke=0, fill=1)
    return y - 8


def info_card_h(w, sub, bullets, size=7.5, lead=10.6):
    pad = 11.0
    inner = w - pad * 2 - 5
    b_h = 0
    for b in bullets:
        b_h += len(wrap(b, "R", size, inner - 9)) * lead + 2.6
    sub_lines = len(wrap(sub, "M", size - 0.2, inner))
    return 26 + sub_lines * 11.4 + 6 + b_h + 20


def info_card(c, x, y_top, w, num, title, en, accent, pale, sub, bullets, metric,
              size=7.5, lead=10.6):
    pad = 11.0
    inner = w - pad * 2 - 5
    h = info_card_h(w, sub, bullets, size, lead)

    rrect(c, x, y_top - h, w, h, r=10, fill=WHITE, stroke=LIGHT, swidth=0.9, shadow=True)
    xr = x + w
    c.setFillColor(accent)
    c.roundRect(xr - 3.4, y_top - h + 13, 3.4, h - 26, 1.7, stroke=0, fill=1)

    c.setFillColor(pale)
    c.circle(xr - 17, y_top - 15, 9.4, stroke=0, fill=1)
    txt(c, xr - 17, y_top - 17.6, num, "B", 9.2, accent, align="center")
    txt(c, xr - 31.5, y_top - 13.4, title, "B", 12.4, NAVY)
    txt(c, xr - 31.5, y_top - 24.6, en, "M", 6.9, GRAY_SOFT)

    yy = y_top - 37.5
    for ln in wrap(sub, "M", size - 0.2, inner):
        txt(c, xr - pad, yy, ln, "M", size - 0.2, accent)
        yy -= 11.4
    yy -= 5
    bullet_list(c, bullets, xr - pad, yy, inner, "R", size, lead, GRAY, accent,
                gap=2.6, indent=9)

    c.setStrokeColor(LIGHT)
    c.setLineWidth(0.8)
    c.line(x + pad, y_top - h + 19.5, xr - pad, y_top - h + 19.5)
    c.setFillColor(accent)
    c.circle(xr - pad - 1.2, y_top - h + 12.2, 2.2, stroke=0, fill=1)
    txt(c, xr - pad - 6.5, y_top - h + 10.3, metric, "M", 7.3, accent)
    return h


def stat_card(c, x, y_top, w, h, value, label, note, color, fill=PAPER):
    rrect(c, x, y_top - h, w, h, r=9, fill=fill, stroke=LIGHT, swidth=0.8)
    c.setFillColor(color)
    c.roundRect(x + w - 26, y_top - 6.2 * mm, 16, 2.4, 1.2, stroke=0, fill=1)
    txt(c, x + w - 10, y_top - 14.4 * mm, value, "B", 14.6, color)
    txt(c, x + w - 10, y_top - 18.2 * mm, label, "R", 6.8, GRAY_SOFT)
    if note:
        txt(c, x + w - 10, y_top - 21.6 * mm, note, "R", 6.2, GRAY_SOFT)


# ---------------------------------------------------------------- page 1: cover
def page_cover(c):
    c.setFillColor(WHITE)
    c.rect(0, 0, PAGE_W, PAGE_H, stroke=0, fill=1)

    panel_h = 114 * mm
    top = PAGE_H - panel_h
    c.setFillColor(NAVY)
    c.rect(0, top, PAGE_W, panel_h, stroke=0, fill=1)
    c.setFillColor(TEAL)
    c.rect(0, top - 3.2, PAGE_W * 0.34, 3.2, stroke=0, fill=1)
    c.setFillColor(AMBER)
    c.rect(PAGE_W * 0.34, top - 3.2, PAGE_W * 0.10, 3.2, stroke=0, fill=1)
    # shield "pyramid" watermark behind the title
    c.saveState()
    shield(c, PAGE_W - 32 * mm, top + 58 * mm, 92 * mm, 112 * mm,
           fill=Color(1, 1, 1, alpha=0.03), stroke=Color(1, 1, 1, alpha=0.10), lw=1.2)
    c.restoreState()

    y = PAGE_H - 15 * mm
    chip(c, PAGE_W - 14 * mm, y - 3, "سند نمادین", "M", 7.8, NAVY, TEAL)
    txt(c, 14 * mm, y, "SECURITY DESIGN NOTE   /   v1.0", "M", 7.0,
        HexColor("#7C8FA1"), align="left")

    xr = PAGE_W - 16 * mm
    y -= 27 * mm
    txt(c, xr, y, "چارچوب امنیت اطلاعات و کنترل دسترسی", "M", 10.4, TEAL)
    y -= 15 * mm
    txt(c, xr, y, "امانت‌سپاری امن", "B", 38, WHITE)
    y -= 15.5 * mm
    txt(c, xr, y, "امانت‌گذاری وسایل؛ وقتی مالکیت موقت، اعتماد می‌سازد", "M", 12.6,
        HexColor("#C7D4E0"))
    y -= 12.5 * mm
    para(c, "محرمانگی، یکپارچگی و دسترس‌پذیری (CIA) در کنار کنترل دسترسی مبتنی بر نقش، "
            "به‌عنوان ستون‌های اعتماد این پلتفرم.",
         xr, y, 114 * mm, "L", 9.3, 15.0, HexColor("#9FB1C1"))

    seal(c, 40 * mm, top + 36 * mm, r=17 * mm, ring=TEAL, face=NAVY_SOFT,
         edge=Color(1, 1, 1, alpha=0.16), label="امانت‌سپاری امن", label_color=TEAL)
    txt(c, 40 * mm, top + 10.5 * mm, "A M A N A T", "M", 6.2, HexColor("#7C8FA1"),
        align="center")

    # hero
    hero_top = top - 5 * mm
    bottom, h = draw_image(c, os.path.join(IMG, "cover-hero.png"), PAGE_W / 2.0,
                           hero_top, 158 * mm)

    # CIA triad chips
    y = bottom - 2 * mm
    labels = [("محرمانگی", TEAL_DARK, TEAL_PALE), ("یکپارچگی", NAVY, HexColor("#E8EEF4")),
              ("دسترس‌پذیری", HexColor("#9A6206"), AMBER_PALE)]
    ws = [sw(t, "M", 8.4) + 22 for t, _, _ in labels]
    total = sum(ws) + 2 * 4 * mm
    xr = PAGE_W / 2.0 + total / 2.0
    for (t, fg, bg), w in zip(labels, ws):
        chip(c, xr, y - 9 * mm, t, "M", 8.4, fg, bg, padx=11, h=18)
        xr -= w + 4 * mm

    # one-line scope note
    yf = bottom - 24 * mm
    dotted(c, M + 6, PAGE_W - M - 6, yf + 6 * mm)
    txt(c, PAGE_W / 2.0, yf,
        "دامنهٔ سند: تجربهٔ امانت‌گیری و امانت‌دهی  ·  دارایی‌های حساس: هویت، اطلاعات تماس، تصاویر وضعیت وسیله",
        "R", 7.4, GRAY_SOFT, align="center")

    # meta strip
    y = M + 30 * mm
    c.setStrokeColor(LIGHT)
    c.setLineWidth(0.9)
    c.line(M, y + 12 * mm, PAGE_W - M, y + 12 * mm)

    cols = [(PAGE_W - M, "تهیه‌کننده", "تیم معماری امنیت محصول"),
            (PAGE_W / 2.0 + 24 * mm, "نسخه", "۱٫۰ — آذر ۱۴۰۴"),
            (M + 32 * mm, "طبقه‌بندی", "عمومی")]
    for xr, label, value in cols:
        txt(c, xr, y, label, "R", 7.4, GRAY_SOFT)
        txt(c, xr, y - 5.4 * mm, value, "M", 8.6, NAVY)

    para(c, "این سند نمونه‌ای نمادین برای مستندسازی امنیت در مرحلهٔ طراحی محصول است و جایگزین "
            "ارزیابی رسمی، آزمون نفوذ یا انطباق حقوقی نیست.",
         PAGE_W - M, y - 12 * mm, CW - 4 * mm, "R", 7.0, 10.4, GRAY_SOFT)
    shield(c, M + 4, M + 3.2 * mm, 9, 11, fill=TEAL, inner=WHITE)
    txt(c, M + 13, M + 3.2 * mm, "%s  ·  %s" % (BRAND, DOC_TAG), "B", 7.2, GRAY_SOFT,
        align="left")
    c.showPage()


def dotted(c, x1, x2, y, color=LIGHT):
    c.saveState()
    c.setStrokeColor(color)
    c.setLineWidth(1.0)
    c.setDash(1.4, 3.2)
    c.line(x1, y, x2, y)
    c.restoreState()


# ---------------------------------------------------------------- page 2: CIA
def page_cia(c, page_no):
    top = page_header(
        c, "بخش ۰۱ — مدل CIA", "سه‌گانهٔ CIA؛ ستون‌های اعتماد",
        "در این پلتفرم، «امانت» تنها واگذاری یک وسیله نیست؛ واگذاری اطلاعات، هویت و مسئولیت است. "
        "مدل CIA امنیت را در سه بُعد هم‌زمان می‌سنجد: چه کسی می‌بیند، داده و وسیله دست‌نخورده می‌ماند "
        "یا نه، و سامانه در لحظهٔ حساس پاسخ می‌دهد یا نه.")

    cards = [
        ("۰۱", "محرمانگی", "Confidentiality", TEAL, TEAL_PALE,
         "فقط افراد مجاز، فقط اطلاعات لازم",
         ["رمزنگاری انتقال با TLS 1.3 و داده در سکون با AES-256",
          "پنهان‌سازی شمارهٔ تماس و آدرس دقیق تا تأیید تحویل",
          "نگهداری کلیدها در KMS و چرخش دوره‌ای کلید"],
         "نشت داده: صفر"),
        ("۰۲", "یکپارچگی", "Integrity", NAVY, HexColor("#E8EEF4"),
         "داده و وسیله، دست‌نخورده و قابل اثبات",
         ["کارت وضعیت با عکس، ویدیو و امضای دیجیتال دو طرف",
          "هش SHA-256 و لاگ فقط‌افزودنی برای هر رکورد تحویل",
          "اثر انگشت وسیله: سریال، رنگ و خط‌وخش‌های ثبت‌شده"],
         "تحویل با ثبت وضعیت: ۱۰۰٪"),
        ("۰۳", "دسترس‌پذیری", "Availability", AMBER, AMBER_PALE,
         "پلتفرم در لحظهٔ تحویل، در دسترس",
         ["معماری چندناحیه‌ای با تغییر خودکار و نسخهٔ پشتیبان",
          "کد تحویل یک‌بارمصرف با قابلیت نمایش آفلاین",
          "هدف: ۹۹٫۹٪ آپ‌تایم، RTO چهار ساعت، RPO پانزده دقیقه"],
         "آپ‌تایم هدف: ۹۹٫۹٪"),
    ]
    gap = 6 * mm
    cw = (CW - 2 * gap) / 3.0

    rows = [
        ["بُعد", "پرسش کلیدی کاربر", "نمونهٔ پیاده‌سازی در پلتفرم", "شاخص سنجش"],
        ["محرمانگی", "چه کسی چه چیزی را می‌بیند؟", "نمایش گام‌به‌گام اطلاعات تماس و آدرس",
         "نشت داده: صفر"],
        ["یکپارچگی", "آیا وسیله سالم بازگشته است؟", "کارت وضعیت با عکس و امضای دو طرف",
         "اختلاف در بازگشت: صفر"],
        ["دسترس‌پذیری", "آیا در لحظهٔ تحویل، سامانه پاسخ می‌دهد؟",
         "کد تحویل آفلاین و معماری چندناحیه‌ای", "آپ‌تایم: ۹۹٫۹٪"],
    ]
    widths = [26 * mm, 52 * mm, 60 * mm, CW - 138 * mm]

    h_img = img_h(os.path.join(IMG, "cia-triad.png"), 114 * mm)
    h_card = max(info_card_h(cw, cd[5], cd[6]) for cd in cards)
    h_tbl = table_height(widths, rows, True, 7.9, 11.4, 7.0, 6.2)
    h_note = 33 * mm

    head_band = 15 * mm
    parts = h_img + h_card + h_tbl + h_note + head_band
    free = (top - 10) - parts - BOTTOM
    g1 = max(5 * mm, min(22 * mm, free / 2.0))

    y = top - 4
    bottom, _ = draw_image(c, os.path.join(IMG, "cia-triad.png"), PAGE_W / 2.0, y, 114 * mm)
    y_cards = bottom - g1

    xr = PAGE_W - M
    for num, title, en, accent, pale, sub, bullets, metric in cards:
        info_card(c, xr - cw, y_cards, cw, num, title, en, accent, pale, sub, bullets, metric)
        xr -= cw + gap
    y = y_cards - h_card - g1

    y = subhead(c, y, "از CIA به سناریوی امانت‌سپاری")
    y = table(c, PAGE_W - M, y - 6, widths, rows, header=True, size=7.9, leading=11.4,
              pad_y=6.2) - g1

    # note
    ytop = y
    rrect(c, M, ytop - h_note, CW, h_note, r=11, fill=TEAL_PALE, stroke=None)
    c.setFillColor(TEAL)
    c.roundRect(PAGE_W - M - 34, ytop - 14.5, 22, 3.0, 1.5, stroke=0, fill=1)
    txt(c, PAGE_W - M - 12, ytop - 11.5, "اصل راهنما: کمینه‌سازی داده", "B", 10.0, NAVY)
    txt(c, PAGE_W - M - 12, ytop - 22.5,
        "آنچه برای تحویل لازم نیست، جمع نکنید؛ آنچه جمع شده و لازم نیست، حذف کنید.",
        "R", 7.4, GRAY)
    facts = [("نگهداشت پیام‌ها", "۹۰ روز پس از پایان امانت"),
             ("نگهداشت لاگ امنیتی", "۱۲ ماه، فقط‌خواندنی"),
             ("دسترسی تیم پشتیبانی", "بدون مشاهدهٔ محتوای پیام")]
    colw = (CW - 24) / 3.0
    xr = PAGE_W - M - 12
    for label, value in facts:
        txt(c, xr, ytop - h_note + 26, label, "R", 7.0, GRAY_SOFT)
        txt(c, xr, ytop - h_note + 15, value, "M", 7.7, NAVY)
        xr -= colw

    footer(c, page_no)
    c.showPage()


# ---------------------------------------------------------------- page 3: access
def page_access(c, page_no):
    top = page_header(
        c, "بخش ۰۲ — کنترل دسترسی", "هر نقش، دقیقاً همان اندازه که لازم است",
        "کنترل دسترسی بر اصل «کمترین امتیاز» و «جداسازی وظایف» بنا شده است: هیچ نقشی بیش از نیاز "
        "کاری خود نمی‌بیند و هیچ اقدام حساسی با یک تأیید تنها انجام نمی‌شود.")

    rows = [
        ["نقش", "دسترسی‌های اصلی", "محدودیت‌های اجباری"],
        [("rich", "مهمان (تأییدنشده)", None), "مرور کاتالوگ و جست‌وجو",
         "بدون شمارهٔ تماس و آدرس دقیق؛ بدون امکان ثبت درخواست"],
        [("rich", "امانت‌گیرنده", None), "درخواست امانت، گفت‌وگو، ودیعه، تأیید تحویل",
         "احراز هویت سطح دو و سقف امانت هم‌زمان"],
        [("rich", "امانت‌دهنده", None), "ثبت وسیله، تأیید درخواست، ثبت وضعیت بازگشت",
         "مشاهدهٔ اطلاعات تماس فقط پس از تأیید درخواست"],
        [("rich", "پشتیبان", None), "مشاهدهٔ تیکت و اجرای بازپرداخت کنترل‌شده",
         "بدون دسترسی به محتوای پیام‌ها؛ نیازمند تأیید دوم"],
        [("rich", "مدیر ارشد", None), "مدیریت نقش‌ها و پیکربندی امنیتی",
         "ورود از شبکهٔ مدیریت و ثبت کامل همهٔ اقدامات"],
    ]
    widths = [40 * mm, 58 * mm, CW - 98 * mm]
    h_tbl = table_height(widths, rows, True, 8.1, 13.0, 7.0, 8.4)
    h_panels = 58 * mm
    h_time = 46 * mm
    h_rules = 33 * mm

    parts = h_tbl + h_panels + h_time + h_rules
    free = (top - 4) - parts - BOTTOM
    g = max(6 * mm, min(20 * mm, free / 3.0))

    y = table(c, PAGE_W - M, top - 2, widths, rows, size=8.1, leading=13.0, pad_y=8.4) - g

    gap = 6 * mm
    pw = (CW - gap) / 2.0
    auth_items = [
        "ورود با شمارهٔ موبایل و کد یک‌بارمصرف",
        "احراز هویت دو مرحله‌ای برای تغییر شماره، بازپرداخت و حذف حساب",
        "نشست کوتاه‌عمر با توکن تازه‌سازی چرخشی",
        "قفل موقت پس از پنج تلاش ناموفق و هشدار ورود مشکوک",
        "خروج خودکار نشست غیرفعال و امکان لغو همهٔ نشست‌ها",
    ]
    used = 30 + sum(len(wrap(t, "R", 7.4, pw - 34)) * 11.0 + 2.8 for t in auth_items) + 6
    off_auth = max(0.0, (h_panels - used) / 2.0)

    # right panel: authentication
    xr = PAGE_W - M
    rrect(c, xr - pw, y - h_panels, pw, h_panels, r=10, fill=PAPER, stroke=LIGHT, swidth=0.9)
    c.setFillColor(TEAL)
    c.roundRect(xr - 14, y - off_auth - 16, 24, 3.0, 1.5, stroke=0, fill=1)
    txt(c, xr - 12, y - off_auth - 12.5, "احراز هویت و صدور مجوز", "B", 10.2, NAVY)
    txt(c, xr - 12, y - off_auth - 23, "هر اقدام حساس، یک تأیید دوباره می‌خواهد.", "R", 7.4,
        GRAY_SOFT)
    bullet_list(c, [
        "ورود با شمارهٔ موبایل و کد یک‌بارمصرف",
        "احراز هویت دو مرحله‌ای برای تغییر شماره، بازپرداخت و حذف حساب",
        "نشست کوتاه‌عمر با توکن تازه‌سازی چرخشی",
        "قفل موقت پس از پنج تلاش ناموفق و هشدار ورود مشکوک",
        "خروج خودکار نشست غیرفعال و امکان لغو همهٔ نشست‌ها",
    ], xr - 12, y - off_auth - 29, pw - 24, "R", 7.4, 11.0, GRAY, TEAL, gap=2.8, indent=10)

    # left panel: three layers
    xl = xr - pw - gap
    rrect(c, xl - pw, y - h_panels, pw, h_panels, r=10, fill=WHITE, stroke=LIGHT, swidth=0.9)
    off_lay = max(0.0, (h_panels - (30 + 3 * 19.6)) / 2.0)
    c.setFillColor(AMBER)
    c.roundRect(xl - 14, y - off_lay - 16, 24, 3.0, 1.5, stroke=0, fill=1)
    txt(c, xl - 12, y - off_lay - 12.5, "سه لایهٔ دفاع در کنترل دسترسی", "B", 10.2, NAVY)
    txt(c, xl - 12, y - off_lay - 23, "لایه‌ها روی هم می‌نشینند، نه به‌جای هم.", "R", 7.4,
        GRAY_SOFT)
    layers = [("لایهٔ ۱ — هویت", "چه کسی وارد می‌شود؟", "ورود و کد یک‌بارمصرف"),
              ("لایهٔ ۲ — نقش", "چه کاری مجاز است؟", "مجوزهای نقش و دامنهٔ مالکیت"),
              ("لایهٔ ۳ — زمینه", "در چه زمان و مکانی؟", "دستگاه، مکان و محدودیت زمانی")]
    ly = y - off_lay - 30
    for name, q, hint in layers:
        rrect(c, xl - 12 - (pw - 24), ly - 17, pw - 24, 18, r=5,
              fill=HexColor("#FFF8EC"), stroke=None)
        txt(c, xl - 18, ly - 6, name, "M", 7.4, HexColor("#8A5A06"))
        txt(c, xl - 18, ly - 14, hint, "R", 6.5, GRAY_SOFT)
        txt(c, xl - (pw - 24) + 5, ly - 6, q, "R", 7.0, NAVY, align="left")
        ly -= 19.6
    y -= h_panels + g

    # golden rules
    rules = [("کمترین امتیاز", "هر نقش فقط مجوزهای لازم برای وظیفهٔ خود را دارد.",
              "دسترسی اضافه، سطح حملهٔ اضافه است.", TEAL),
             ("جداسازی وظایف", "تأیید تحویل و بازپرداخت ودیعه دو امضای جدا می‌خواهد.",
              "هیچ‌کس تنها تصمیم نمی‌گیرد.", NAVY),
             ("دفاع در عمق", "هویت، نقش و زمینه هم‌زمان بررسی می‌شوند.",
              "یک لایهٔ شکسته، کل سامانه را نمی‌شکند.", AMBER),
             ("بازبینی مستمر", "هر دسترسی تاریخ انقضا و بازبینی دوره‌ای دارد.",
              "دسترسی بی‌صاحب، اولین هدف سوءاستفاده است.", TEAL)]
    rgap = 5 * mm
    rw = (CW - 3 * rgap) / 4.0
    xr = PAGE_W - M
    for title, desc, note, accent in rules:
        x = xr - rw
        rrect(c, x, y - h_rules, rw, h_rules, r=10, fill=WHITE, stroke=LIGHT, swidth=0.85)
        c.setFillColor(accent)
        c.roundRect(xr - 27, y - 6.4 * mm, 16, 2.6, 1.3, stroke=0, fill=1)
        txt(c, xr - 11, y - 14.6 * mm, title, "B", 9.6, NAVY)
        dy = para(c, desc, xr - 11, y - 17.6 * mm, rw - 22, "R", 7.0, 10.0, GRAY)
        c.setStrokeColor(LIGHT)
        c.setLineWidth(0.7)
        c.line(x + 11, dy - 6.4, xr - 11, dy - 6.4)
        qy = dy - 15.0
        for ln in wrap(note, "R", 6.6, rw - 22)[:2]:
            txt(c, xr - 11, qy, ln, "R", 6.6, GRAY_SOFT)
            qy -= 8.6
        xr -= rw + rgap
    y -= h_rules + g

    # timeline
    ytop = y
    rrect(c, M, ytop - h_time, CW, h_time, r=11, fill=WHITE, stroke=LIGHT, swidth=0.9)
    c.setFillColor(NAVY)
    c.roundRect(PAGE_W - M - 26, ytop - 15, 14, 3.0, 1.5, stroke=0, fill=1)
    txt(c, PAGE_W - M - 12, ytop - 14, "چرخهٔ حیات دسترسی", "B", 10.4, NAVY)
    txt(c, PAGE_W - M - 12, ytop - 24.5,
        "صدور دسترسی، امضای یک تعهد است؛ هر بازبینی، تمدید یا لغو آن.", "R", 7.2, GRAY_SOFT)

    steps = [("۱", "درخواست", "کاربر دلیل دسترسی را ثبت می‌کند"),
             ("۲", "تأیید هویت", "مدارک و شماره تأیید می‌شود"),
             ("۳", "اعطای نقش", "فقط مجوزهای لازم صادر می‌شود"),
             ("۴", "بازبینی فصلی", "مجوز بی‌استفاده حذف می‌شود"),
             ("۵", "لغو فوری", "با گزارش تخلف یا پایان همکاری")]
    n = len(steps)
    colw = (CW - 26) / n
    line_y = ytop - h_time / 2.0 + 2
    dotted(c, M + 16, PAGE_W - M - 16, line_y, LIGHT)
    xr = PAGE_W - M - 13
    for i, (num, name, desc) in enumerate(steps):
        cx = xr - colw / 2.0
        c.setFillColor(WHITE)
        c.circle(cx, line_y, 8.4, stroke=0, fill=1)
        c.setFillColor(TEAL if i < n - 1 else AMBER)
        c.circle(cx, line_y, 6.4, stroke=0, fill=1)
        txt(c, cx, line_y - 2.5, num, "B", 7.2, WHITE, align="center")
        txt(c, cx, line_y - 19, name, "B", 7.8, NAVY, align="center")
        for j, ln in enumerate(wrap(desc, "R", 6.6, colw - 6)):
            txt(c, cx, line_y - 28 - j * 8.4, ln, "R", 6.6, GRAY_SOFT, align="center")
        xr -= colw

    footer(c, page_no)
    c.showPage()


# ---------------------------------------------------------------- page 4: matrix
def page_monitor(c, page_no):
    top = page_header(
        c, "بخش ۰۳ — ماتریس و پایش", "مجوز، پایش و پاسخ",
        "دسترسی بدون پایش، اعتماد نیست؛ فرصت است. ماتریس زیر مرزهای مجاز را روشن می‌کند و "
        "بخش‌های بعدی نشان می‌دهد هر اقدام چگونه قابل ردیابی و هر رخداد چگونه قابل پاسخ است.")

    ok = ("chip", "مجاز", TEAL_DARK, TEAL_PALE)
    cond = ("chip", "با تأیید", HexColor("#8A5A06"), AMBER_PALE)
    no = ("chip", "—", GRAY_SOFT, HexColor("#F0F4F7"))
    rows = [
        ["عملیات", "مهمان", "امانت‌گیرنده", "امانت‌دهنده", "پشتیبان"],
        ["مشاهدهٔ جزئیات عمومی وسیله", ok, ok, ok, ok],
        ["مشاهدهٔ شمارهٔ تماس مالک", no, ok, ok, no],
        ["ثبت درخواست امانت", no, ok, no, no],
        ["تأیید تحویل و بازگشت", no, ok, ok, no],
        ["بازپرداخت ودیعه", no, no, no, cond],
        ["تغییر نقش و تنظیمات امنیتی", no, no, no, no],
    ]
    widths = [CW - 4 * 29 * mm, 29 * mm, 29 * mm, 29 * mm, 29 * mm]
    h_m = table_height(widths, rows, True, 7.8, 11.0, 7.0, 5.4)

    trows = [
        ["تهدید", "مسیر رخداد", "کنترل کاهنده", "باقیمانده"],
        ["جعل هویت", "دسترسی به شمارهٔ موبایل دیگری",
         "کد یک‌بارمصرف + بررسی دستگاه آشنا", ("chip", "کم", TEAL_DARK, TEAL_PALE)],
        ["سوءاستفاده از وسیله", "اجارهٔ کوتاه و عدم بازگشت",
         "ودیعهٔ قابل تنظیم، اعتبار و محدودیت هم‌زمان",
         ("chip", "متوسط", HexColor("#8A5A06"), AMBER_PALE)],
        ["نشت اطلاعات تماس", "افشای شماره و آدرس پیش از تحویل",
         "پنهان‌سازی تا تأیید و ثبت هر مشاهده", ("chip", "کم", TEAL_DARK, TEAL_PALE)],
        ["دستکاری وضعیت وسیله", "اختلاف بر سر آسیب هنگام بازگشت",
         "کارت وضعیت امضاشده و هش تصویر", ("chip", "کم", TEAL_DARK, TEAL_PALE)],
        ["قطع سرویس در تحویل", "از دسترس خارج شدن سامانه",
         "کد آفلاین، چندناحیه‌ای و تمرین بازگردانی", ("chip", "کم", TEAL_DARK, TEAL_PALE)],
    ]
    twidths = [30 * mm, 44 * mm, CW - 96 * mm, 22 * mm]
    h_t = table_height(twidths, trows, True, 7.7, 10.8, 7.0, 7.2)

    h_band = 46 * mm
    free = top - h_m - h_t - h_band - (8 + 12 + 9) - BOTTOM
    g1 = spread(free, 2, 6 * mm, 22 * mm)

    y = table(c, PAGE_W - M, top - 2, widths, rows, size=7.8, leading=11.0, pad_y=5.4) - g1
    y = subhead(c, y, "مدل تهدید و کنترل‌های کاهنده")
    y = table(c, PAGE_W - M, y - 6, twidths, trows, size=7.7, leading=10.8, pad_y=7.2) - g1

    # monitoring band
    ytop = BOTTOM + h_band
    h_band = ytop - BOTTOM
    rrect(c, M, ytop - h_band, CW, h_band, r=11, fill=NAVY, stroke=None)
    txt(c, PAGE_W - M - 13, ytop - 17, "پایش، لاگ و پاسخ به رخداد", "B", 11.4, WHITE)
    txt(c, PAGE_W - M - 13, ytop - 28, "هر اقدام حساس، یک ردیف؛ هر ردیف، یک شاهد.",
        "R", 7.4, HexColor("#9FB1C1"))
    c.setStrokeColor(Color(1, 1, 1, alpha=0.14))
    c.setLineWidth(0.8)
    c.line(M + 13, ytop - 36, PAGE_W - M - 13, ytop - 36)

    items = [("لاگ فقط‌افزودنی",
              "ورود، تغییر مجوز و تحویل با زمان، نشانی و شناسهٔ دستگاه ثبت می‌شود", TEAL),
             ("هشدار زنده",
              "دستگاه تازه، درخواست انبوه و تلاش ناموفق مکرر به تیم امنیت اعلام می‌شود", AMBER),
             ("بازبینی دسترسی",
              "گزارش فصلی «چه کسی به چه چیزی دسترسی دارد» و حذف مجوز بی‌استفاده", TEAL),
             ("سناریوی پاسخ",
              "شناسایی، مهار، اطلاع‌رسانی به کاربر و بازگردانی سرویس در چهار گام", AMBER)]
    colw = (CW - 26) / 4.0
    xr = PAGE_W - M - 13
    for title, desc, color in items:
        c.setFillColor(color)
        c.circle(xr - 2.6, ytop - 47.2, 2.4, stroke=0, fill=1)
        txt(c, xr - 8.5, ytop - 49, title, "B", 8.0, WHITE)
        para(c, desc, xr, ytop - 53, colw - 13, "R", 6.8, 10.4, HexColor("#9FB1C1"))
        xr -= colw

    chips = [("تمرین بازگردانی", "هر ۶ ماه"), ("گزارش شفاف", "به کاربران"),
             ("ممیزی مستقل", "سالانه"), ("زمان پاسخ رخداد", "کمتر از ۱۵ دقیقه")]
    pad_b = 11.0
    chips_y = ytop - h_band + pad_b
    ch_gap = 4 * mm
    chw = (CW - 26 - 3 * ch_gap) / 4.0
    xr = PAGE_W - M - 13
    for label, value in chips:
        c.saveState()
        c.setFillColor(Color(1, 1, 1, alpha=0.06))
        c.roundRect(xr - chw, chips_y, chw, 15, 5, stroke=0, fill=1)
        c.restoreState()
        txt(c, xr - 7, chips_y + 4.6, label, "R", 6.6, HexColor("#9FB1C1"))
        txt(c, xr - chw + 7, chips_y + 4.6, value, "M", 7.2, TEAL, align="left")
        xr -= chw + ch_gap

    footer(c, page_no)
    c.showPage()


# ---------------------------------------------------------------- page 5: closing
def page_closing(c, page_no):
    top = page_header(
        c, "بخش ۰۴ — اجرا و پاسخ‌گویی", "نقشهٔ راه، شاخص‌ها و چک‌لیست",
        "امنیت یک وضعیت نیست، یک تمرین مداوم است. سه گام زیر مسیر رسیدن از طرح اولیه به پلتفرم "
        "قابل اعتماد را مشخص می‌کند و شاخص‌ها نشان می‌دهند کجا ایستاده‌ایم.")

    phases = [("گام ۰۱", "پایه‌گذاری", TEAL, TEAL_PALE, "ماه ۱ تا ۲",
               ["احراز هویت و سقف امانت", "رمزنگاری انتقال و سکون", "کارت وضعیت تحویل"]),
              ("گام ۰۲", "کنترل و پایش", NAVY, HexColor("#E8EEF4"), "ماه ۳ تا ۵",
               ["ماتریس مجوزها و نقش‌ها", "لاگ فقط‌افزودنی و هشدار", "بازبینی فصلی دسترسی"]),
              ("گام ۰۳", "اعتماد و تداوم", AMBER, AMBER_PALE, "ماه ۶ به بعد",
               ["تمرین بازگردانی و رخداد", "گزارش شفاف به کاربران", "ممیزی مستقل امنیتی"])]
    gap = 6 * mm
    cw = (CW - 2 * gap) / 3.0
    h_ph = 40 * mm
    h_kpi = 26 * mm
    h_chk = 45 * mm
    h_close = 33 * mm
    head = 9.0                      # subhead bar

    parts = h_ph + (head + h_kpi) + (head + h_chk) + h_close
    free = (top - 4) - parts - BOTTOM
    g = max(5 * mm, min(26 * mm, free / 3.0))

    y = top - 2
    xr = PAGE_W - M
    for tag, title, accent, pale, when, items in phases:
        x = xr - cw
        rrect(c, x, y - h_ph, cw, h_ph, r=10, fill=WHITE, stroke=LIGHT, swidth=0.9,
              shadow=True)
        c.saveState()
        p = c.beginPath()
        p.roundRect(x, y - h_ph, cw, h_ph, 10)
        c.clipPath(p, stroke=0, fill=0)
        c.setFillColor(pale)
        c.rect(x, y - 9.5 * mm, cw, 9.5 * mm, stroke=0, fill=1)
        c.restoreState()
        txt(c, xr - 11, y - 6.4 * mm, tag, "M", 7.2, accent)
        txt(c, xr - 11 - sw(tag, "M", 7.2) - 7, y - 6.4 * mm, when, "R", 6.6, GRAY_SOFT)
        txt(c, xr - 11, y - 14.8 * mm, title, "B", 11.0, NAVY)
        yy = y - 20.6 * mm
        step = min(7.0 * mm, max(6.0 * mm, (h_ph - 34) / 3.0))
        for it in items:
            c.setFillColor(accent)
            c.circle(xr - 5.2, yy + 2.5, 1.8, stroke=0, fill=1)
            txt(c, xr - 9.8, yy, it, "R", 7.3, GRAY)
            yy -= step
        xr -= cw + gap
    y -= h_ph + g

    y = subhead(c, y, "شاخص‌های کلیدی امنیت")
    y -= 4
    stats = [("۹۹٫۹٪", "آپ‌تایم هدف", "سرویس در دسترس", TEAL),
             ("۴ ساعت", "بازگردانی سرویس", "هدف RTO", NAVY),
             ("۱۵ دقیقه", "بیشترین دادهٔ از دست‌رفته", "هدف RPO", AMBER),
             ("صفر", "نشت دادهٔ تأییدشده", "در هر نسخه", ROSE)]
    sgap = 5 * mm
    sw_ = (CW - 3 * sgap) / 4.0
    xr = PAGE_W - M
    for val, lbl, note, color in stats:
        stat_card(c, xr - sw_, y, sw_, h_kpi, val, lbl, note, color)
        xr -= sw_ + sgap
    y -= h_kpi + g

    y = subhead(c, y, "چک‌لیست کوتاه پیش از انتشار")
    y -= 5
    checks = ["دسترسی پیش‌فرض بسته است و هر نقش جداگانه صادر می‌شود",
              "اقدامات حساس با احراز هویت دوباره محافظت می‌شوند",
              "هر تحویل، عکس و امضای دو طرف را ثبت می‌کند",
              "لاگ‌ها فقط‌افزودنی و مستقل از پایگاه دادهٔ اصلی‌اند",
              "نسخهٔ پشتیبان و تمرین بازگردانی انجام شده است",
              "بازبینی دوره‌ای دسترسی روی تقویم تیم است"]
    colw = (CW - 7 * mm) / 2.0
    row_h = h_chk / 3.0
    xr = PAGE_W - M
    ry = y
    for i, text in enumerate(checks):
        if i == 3:
            xr = PAGE_W - M - colw - 7 * mm
            ry = y
        rrect(c, xr - colw, ry - row_h + 6, colw, row_h - 3, r=6, fill=WHITE, stroke=LIGHT,
              swidth=0.8)
        c.setFillColor(TEAL_PALE)
        c.circle(xr - 13, ry - row_h / 2.0 + 7, 6.0, stroke=0, fill=1)
        check_icon(c, xr - 13, ry - row_h / 2.0 + 6.6, TEAL_DARK, 7.6, 1.35)
        txt(c, xr - 24, ry - row_h / 2.0 + 4.4, text, "R", 7.4, GRAY)
        ry -= row_h
    y -= h_chk + g

    # closing quote bar
    ytop = max(y, BOTTOM + h_close)
    rrect(c, M, ytop - h_close, CW, h_close, r=12, fill=TEAL_PALE, stroke=None)
    shield(c, M + 18 * mm, ytop - h_close / 2.0, 22 * mm, 25 * mm,
           fill=Color(1, 1, 1, alpha=0.6), stroke=TEAL, lw=1.0, inner=TEAL)
    coff = max(0.0, (h_close - 30 * mm) / 2.0)
    txt(c, PAGE_W - M - 13, ytop - coff - 11.5 * mm,
        "امانت، پیش از آن‌که یک قابلیت محصول باشد، یک قرارداد اجتماعی است.",
        "B", 11.6, NAVY)
    txt(c, PAGE_W - M - 13, ytop - coff - 19.0 * mm,
        "محرمانگی، یکپارچگی، دسترس‌پذیری و کنترل دسترسی، همان چهار ستونی هستند که این قرارداد را نگه می‌دارند.",
        "R", 7.9, GRAY)
    txt(c, PAGE_W - M - 13, ytop - coff - 25.4 * mm,
        "%s  ·  %s  ·  نسخهٔ ۱٫۰" % (BRAND, DOC_TAG), "M", 6.9, TEAL_DARK)

    footer(c, page_no)
    c.showPage()


# ---------------------------------------------------------------- build
def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    register_fonts()
    c = rl_canvas.Canvas(OUT, pagesize=A4)
    c.setTitle("امانت‌سپاری امن — امنیت CIA و کنترل دسترسی")
    c.setAuthor("تیم معماری امنیت محصول")
    c.setSubject("سند نمادین امنیت اطلاعات برای پلتفرم امانت‌گذاری وسایل")
    c.setKeywords("امانت‌گذاری, امنیت, CIA, محرمانگی, یکپارچگی, دسترس‌پذیری, کنترل دسترسی, RBAC")

    pages = [
        ("cover", "جلد — امانت‌سپاری امن", page_cover, ()),
        ("cia", "بخش ۰۱ — سه‌گانهٔ CIA", page_cia, (2,)),
        ("access", "بخش ۰۲ — کنترل دسترسی", page_access, (3,)),
        ("monitor", "بخش ۰۳ — ماتریس، پایش و پاسخ", page_monitor, (4,)),
        ("closing", "بخش ۰۴ — اجرا و چک‌لیست", page_closing, (5,)),
    ]
    for key, label, fn, args in pages:
        fn(c, *args)
    c.save()
    print("written:", OUT)


if __name__ == "__main__":
    main()
