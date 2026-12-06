# ابزار ساخت PDF سند امنیت (فارسی / راست‌به‌چپ)

این پوشه شامل اسکریپت‌های تولید سند `docs/amanat-secure-cia-access-control.pdf` است.
سند با **ReportLab** و فونت **Vazirmatn** ساخته می‌شود؛ متن فارسی با `arabic-reshaper`
و `python-bidi` شکل‌دهی و راست‌به‌چپ می‌شود و همهٔ چیدمان‌ها (کارت، جدول، تایم‌لاین) به‌صورت
RTL اندازه‌گیری و ترسیم می‌شوند.

## راه‌اندازی

```bash
python3 -m venv .venv-pdf
.venv-pdf/bin/pip install reportlab arabic-reshaper python-bidi fonttools pillow pypdfium2
.venv-pdf/bin/python scripts/build_pdf.py      # خروجی: docs/amanat-secure-cia-access-control.pdf
```

پیش‌نمایش صفحه‌ها برای بازبینی بصری:

```bash
.venv-pdf/bin/python - <<'PY'
import pypdfium2 as pdfium
pdf = pdfium.PdfDocument("docs/amanat-secure-cia-access-control.pdf")
for i in range(len(pdf)):
    pdf[i].render(scale=1.6).to_pil().save(f"/tmp/pg{i+1}.png")
PY
```

## ساختار فایل‌ها

| مسیر | توضیح |
| --- | --- |
| `scripts/fa_pdf.py` | ابزارهای RTL: شکل‌دهی متن، شکستن خط، جدول، کارت، مهر نمادین، رنگ‌ها |
| `scripts/build_pdf.py` | ساخت پنج صفحهٔ سند (جلد، CIA، کنترل دسترسی، ماتریس و پایش، اجرا و چک‌لیست) |
| `assets/fonts/` | فونت Vazirmatn (Regular / Medium / Bold / Light) |
| `assets/img/` | تصویرهای برداری‌مانند تولیدشده برای سند |
| `docs/` | خروجی PDF |

## نکته

متن‌های سند نمونه و نمادین‌اند؛ پیش از استفادهٔ رسمی، اعداد و سیاست‌ها را با وضعیت واقعی
محصول جایگزین کنید.
