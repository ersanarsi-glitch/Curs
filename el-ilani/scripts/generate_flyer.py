#!/usr/bin/env python3
"""
Ege Demir Solar — A5 El İlanı (matbaa baskısına hazır)

Teknik spesifikasyon:
  Trim (kesim)     : 148 × 210 mm (ISO A5)
  Bleed (taşma)    : 3 mm → toplam içerik alanı 154 × 216 mm
  Crop mark payı   : 10 mm
  Media box        : 174 × 236 mm
  Renk             : CMYK (vektörler + gömülü CMYK görsel)
  Çözünürlük       : 300 DPI
  Font             : Montserrat (PDF'e gömülü)
  Yüz              : Tek yüz (el ilanı)
"""

from __future__ import annotations

import math
import shutil
import subprocess
from pathlib import Path

from reportlab.lib.colors import CMYKColor, Color
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
FONTS = ASSETS / "fonts"
OUTPUT = ROOT / "output"

TRIM_W, TRIM_H = 148 * mm, 210 * mm
BLEED = 3 * mm
MARK_MARGIN = 10 * mm
PAGE_W = TRIM_W + 2 * BLEED + 2 * MARK_MARGIN
PAGE_H = TRIM_H + 2 * BLEED + 2 * MARK_MARGIN
OX = MARK_MARGIN + BLEED
OY = MARK_MARGIN + BLEED
SAFE = 5 * mm

NAVY = CMYKColor(1.0, 0.72, 0.0, 0.38)
NAVY_DEEP = CMYKColor(1.0, 0.80, 0.0, 0.58)
GOLD = CMYKColor(0.0, 0.25, 0.95, 0.0)
GOLD_DARK = CMYKColor(0.0, 0.35, 1.0, 0.05)
GREEN = CMYKColor(0.70, 0.0, 0.80, 0.20)
WHITE = CMYKColor(0, 0, 0, 0)
BLACK = CMYKColor(0, 0, 0, 1)
BODY = CMYKColor(0, 0, 0, 0.58)


def register_fonts() -> None:
    pdfmetrics.registerFont(TTFont("Montserrat", str(FONTS / "Montserrat-Regular.ttf")))
    pdfmetrics.registerFont(TTFont("Montserrat-Med", str(FONTS / "Montserrat-Medium.ttf")))
    pdfmetrics.registerFont(TTFont("Montserrat-Semi", str(FONTS / "Montserrat-SemiBold.ttf")))
    pdfmetrics.registerFont(TTFont("Montserrat-Bold", str(FONTS / "Montserrat-Bold.ttf")))


def wrap_text(c: canvas.Canvas, text: str, font: str, size: float, max_w: float) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        trial = f"{cur} {w}".strip()
        if c.stringWidth(trial, font, size) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_image_cover(
    c: canvas.Canvas,
    path: Path,
    x: float,
    y: float,
    box_w: float,
    box_h: float,
) -> None:
    """Scale an image to cover a box, preserving aspect ratio.

    Fitting the image inside the box letterboxes it. The hero photo is wider
    than the 154×91 mm bleed slot is tall relative to the photo, so a fit
    leaves white strips inside the A5 trim.
    """
    img = ImageReader(str(path))
    iw, ih = img.getSize()
    scale = max(box_w / iw, box_h / ih)
    draw_w = iw * scale
    draw_h = ih * scale
    c.drawImage(
        img,
        x + (box_w - draw_w) / 2,
        y + (box_h - draw_h) / 2,
        width=draw_w,
        height=draw_h,
        preserveAspectRatio=False,
        mask="auto",
    )


def draw_crop_marks(c: canvas.Canvas) -> None:
    c.saveState()
    c.setStrokeColor(BLACK)
    c.setLineWidth(0.25)
    mark_len = 6 * mm
    gap = BLEED
    x0, y0 = OX, OY
    x1, y1 = OX + TRIM_W, OY + TRIM_H

    for x in (x0, x1):
        for y in (y0, y1):
            if x == x0:
                c.line(x - gap - mark_len, y, x - gap, y)
            else:
                c.line(x + gap, y, x + gap + mark_len, y)
            if y == y0:
                c.line(x, y - gap - mark_len, x, y - gap)
            else:
                c.line(x, y + gap, x, y + gap + mark_len)

    c.setDash(1, 1.5)
    c.setStrokeColor(CMYKColor(0, 0, 0, 0.30))
    c.rect(OX - BLEED, OY - BLEED, TRIM_W + 2 * BLEED, TRIM_H + 2 * BLEED, stroke=1, fill=0)
    c.restoreState()


def draw_logo(c: canvas.Canvas, cx: float, cy: float) -> None:
    """ED monogram + güneş — orijinal markaya yakın vektör logo."""
    c.saveState()
    sun_cx = cx + 5.5 * mm
    sun_cy = cy + 1.8 * mm
    c.setFillColor(GOLD)
    c.circle(sun_cx, sun_cy, 7.8 * mm, stroke=0, fill=1)
    c.setStrokeColor(GOLD_DARK)
    c.setLineWidth(1.1)
    for ang in range(-50, 210, 30):
        rad = math.radians(ang)
        r0, r1 = 8.5 * mm, 11.2 * mm
        c.line(
            sun_cx + r0 * math.cos(rad),
            sun_cy + r0 * math.sin(rad),
            sun_cx + r1 * math.cos(rad),
            sun_cy + r1 * math.sin(rad),
        )

    c.setFillColor(NAVY)
    c.setFont("Montserrat-Bold", 28)
    c.drawString(cx - 11 * mm, cy - 3.5 * mm, "E")
    c.drawString(cx - 1.2 * mm, cy - 3.5 * mm, "D")

    # D içinde panel çizgileri (sadece D harfinin gövdesinde)
    c.setStrokeColor(NAVY)
    c.setLineWidth(1.0)
    base_x = cx + 5.8 * mm
    for i, dy in enumerate((2.2, 0.2, -1.8)):
        y = cy + dy * mm
        c.line(base_x, y, base_x + (4.6 - i * 0.3) * mm, y + 0.85 * mm)
    c.restoreState()


def draw_icon_wallet(c: canvas.Canvas, x: float, y: float) -> None:
    c.saveState()
    c.setFillColor(NAVY)
    c.roundRect(x, y, 9.5 * mm, 7.2 * mm, 1.1 * mm, stroke=0, fill=1)
    c.setFillColor(GOLD)
    c.circle(x + 6.8 * mm, y + 3.4 * mm, 2.3 * mm, stroke=0, fill=1)
    c.setFillColor(GOLD_DARK)
    c.circle(x + 5.4 * mm, y + 4.4 * mm, 1.7 * mm, stroke=0, fill=1)
    c.setFillColor(NAVY_DEEP)
    c.setFont("Montserrat-Bold", 4.5)
    c.drawCentredString(x + 6.8 * mm, y + 2.4 * mm, "₺")
    c.restoreState()


def draw_icon_globe(c: canvas.Canvas, x: float, y: float) -> None:
    c.saveState()
    cx, cy = x + 4.6 * mm, y + 4.2 * mm
    c.setFillColor(CMYKColor(0.45, 0.0, 0.35, 0.0))
    c.setStrokeColor(GREEN)
    c.setLineWidth(1.15)
    c.circle(cx, cy, 4.1 * mm, stroke=1, fill=1)
    c.line(cx - 4.1 * mm, cy, cx + 4.1 * mm, cy)
    c.ellipse(cx - 1.7 * mm, cy - 4.1 * mm, cx + 1.7 * mm, cy + 4.1 * mm, stroke=1, fill=0)
    c.setFillColor(GREEN)
    path = c.beginPath()
    path.moveTo(cx + 2.2 * mm, cy + 1.8 * mm)
    path.curveTo(cx + 6.5 * mm, cy + 5.5 * mm, cx + 7.5 * mm, cy + 0.5 * mm, cx + 3.2 * mm, cy)
    path.close()
    c.drawPath(path, stroke=0, fill=1)
    c.restoreState()


def draw_icon_chart(c: canvas.Canvas, x: float, y: float) -> None:
    c.saveState()
    c.setFillColor(GOLD)
    for i, h in enumerate((3.4, 5.2, 7.4)):
        c.rect(x + i * 3.3 * mm, y, 2.5 * mm, h * mm, stroke=0, fill=1)
    c.setStrokeColor(NAVY)
    c.setFillColor(NAVY)
    c.setLineWidth(1.25)
    c.line(x + 0.4 * mm, y + 1.8 * mm, x + 9.4 * mm, y + 8.8 * mm)
    path = c.beginPath()
    path.moveTo(x + 9.6 * mm, y + 9.1 * mm)
    path.lineTo(x + 7.0 * mm, y + 8.7 * mm)
    path.lineTo(x + 8.9 * mm, y + 6.7 * mm)
    path.close()
    c.drawPath(path, stroke=0, fill=1)
    c.restoreState()


def draw_icon_battery(c: canvas.Canvas, x: float, y: float) -> None:
    c.saveState()
    c.setFillColor(GOLD)
    c.roundRect(x, y + 0.6 * mm, 8.2 * mm, 7.0 * mm, 1.0 * mm, stroke=0, fill=1)
    c.rect(x + 8.2 * mm, y + 2.6 * mm, 1.5 * mm, 3.0 * mm, stroke=0, fill=1)
    c.setFillColor(WHITE)
    path = c.beginPath()
    path.moveTo(x + 5.0 * mm, y + 7.0 * mm)
    path.lineTo(x + 2.8 * mm, y + 4.3 * mm)
    path.lineTo(x + 4.3 * mm, y + 4.3 * mm)
    path.lineTo(x + 3.4 * mm, y + 1.5 * mm)
    path.lineTo(x + 6.2 * mm, y + 4.7 * mm)
    path.lineTo(x + 4.7 * mm, y + 4.7 * mm)
    path.close()
    c.drawPath(path, stroke=0, fill=1)
    c.restoreState()


def draw_feature(c: canvas.Canvas, x: float, y: float, w: float, title: str, body: str, icon_fn) -> None:
    icon_fn(c, x, y + 1.5 * mm)
    tx = x + 12.5 * mm
    tw = w - 12.5 * mm
    c.setFillColor(NAVY)
    c.setFont("Montserrat-Bold", 8.2)
    lines = wrap_text(c, title, "Montserrat-Bold", 8.2, tw)
    ty = y + 7.2 * mm
    for i, line in enumerate(lines):
        c.drawString(tx, ty - i * 9.5, line)
    by = ty - len(lines) * 9.5 - 1.5
    c.setFillColor(BODY)
    c.setFont("Montserrat", 7.0)
    for i, line in enumerate(wrap_text(c, body, "Montserrat", 7.0, tw)):
        c.drawString(tx, by - i * 8.8, line)


def build_pdf(path: Path) -> None:
    register_fonts()
    OUTPUT.mkdir(parents=True, exist_ok=True)

    c = canvas.Canvas(str(path), pagesize=(PAGE_W, PAGE_H))
    c.setTitle("Ege Demir Solar — A5 El İlanı (Baskıya Hazır)")
    c.setAuthor("Ege Demir Solar")
    c.setSubject("A5 el ilanı | CMYK | 3mm bleed | 300 DPI | tek yüz")
    c.setCreator("Ege Demir Solar matbaa pipeline")

    # Bleed alanı beyaz zemin
    c.setFillColor(WHITE)
    c.rect(OX - BLEED, OY - BLEED, TRIM_W + 2 * BLEED, TRIM_H + 2 * BLEED, stroke=0, fill=1)

    c.saveState()
    clip = c.beginPath()
    clip.rect(OX - BLEED, OY - BLEED, TRIM_W + 2 * BLEED, TRIM_H + 2 * BLEED)
    c.clipPath(clip, stroke=0, fill=0)

    # Hero
    hero_h = 88 * mm
    hero = ASSETS / "hero-print-cmyk.jpg"
    if not hero.exists():
        hero = ASSETS / "hero-print-rgb.jpg"
    draw_image_cover(
        c,
        hero,
        OX - BLEED,
        OY + TRIM_H - hero_h,
        TRIM_W + 2 * BLEED,
        hero_h + BLEED,
    )

    # Soft fade to white
    fade_y0 = OY + TRIM_H - 28 * mm
    for i in range(48):
        c.setFillColor(Color(1, 1, 1, alpha=min(1.0, (i / 47) ** 1.35)))
        c.rect(OX - BLEED, fade_y0 + i * (20 * mm / 48), TRIM_W + 2 * BLEED, 20 * mm / 48 + 0.4, stroke=0, fill=1)

    cx = OX + TRIM_W / 2

    # Logo + brand (üst güvenli alanda)
    logo_cy = OY + TRIM_H - 20 * mm
    draw_logo(c, cx, logo_cy)

    c.setFillColor(NAVY)
    c.setFont("Montserrat-Bold", 15.5)
    c.drawCentredString(cx, logo_cy - 15 * mm, "EGE DEMİR SOLAR")

    slogan = "ENERJİMİZ GELECEĞE"
    c.setFont("Montserrat-Med", 7.2)
    sw = c.stringWidth(slogan, "Montserrat-Med", 7.2)
    sy = logo_cy - 20.5 * mm
    c.setStrokeColor(NAVY)
    c.setLineWidth(0.55)
    c.line(cx - sw / 2 - 16 * mm, sy + 1.4, cx - sw / 2 - 2.5 * mm, sy + 1.4)
    c.line(cx + sw / 2 + 2.5 * mm, sy + 1.4, cx + sw / 2 + 16 * mm, sy + 1.4)
    c.setFillColor(NAVY)
    c.drawCentredString(cx, sy, slogan)

    # Headlines
    content_left = OX + SAFE
    content_w = TRIM_W - 2 * SAFE

    headline = "GÜNEŞİN GÜCÜNÜ KEŞFEDİN VE FATURALARDAN KURTULUN!"
    c.setFillColor(NAVY)
    c.setFont("Montserrat-Bold", 12.8)
    hy = OY + TRIM_H - 100 * mm
    for i, line in enumerate(wrap_text(c, headline, "Montserrat-Bold", 12.8, content_w)):
        c.drawCentredString(cx, hy - i * 15.2, line)

    # Typo düzeltildi: "Atın Atın" → "Atın"
    sub = "Ege Demir Solar ile Enerji Bağımsızlığına Adım Atın ve Geleceğe Yatırım Yapın."
    c.setFont("Montserrat", 8.0)
    c.setFillColor(BODY)
    sub_y = hy - 36
    for i, line in enumerate(wrap_text(c, sub, "Montserrat", 8.0, content_w * 0.96)):
        c.drawCentredString(cx, sub_y - i * 10.5, line)

    # Section title
    sec = "NEDEN GÜNEŞ PANELLERİ?"
    c.setFont("Montserrat-Bold", 9.5)
    c.setFillColor(NAVY)
    sec_y = sub_y - 28
    sec_w = c.stringWidth(sec, "Montserrat-Bold", 9.5)
    c.setStrokeColor(NAVY)
    c.setLineWidth(0.65)
    c.line(cx - sec_w / 2 - 16 * mm, sec_y + 2.2, cx - sec_w / 2 - 2.5 * mm, sec_y + 2.2)
    c.line(cx + sec_w / 2 + 2.5 * mm, sec_y + 2.2, cx + sec_w / 2 + 16 * mm, sec_y + 2.2)
    c.drawCentredString(cx, sec_y, sec)

    col_w = (content_w - 5 * mm) / 2
    row1 = sec_y - 24 * mm
    row2 = row1 - 26 * mm
    left_x = content_left
    right_x = content_left + col_w + 5 * mm

    draw_feature(
        c, left_x, row1, col_w,
        "Aylık %90'a Varan Tasarruf.",
        "Elektrik maliyetlerinizi minimize edin.",
        draw_icon_wallet,
    )
    draw_feature(
        c, right_x, row1, col_w,
        "Yeşil Enerji, Temiz Çevre.",
        "Karbon ayak izinizi azaltın, geleceği koruyun.",
        draw_icon_globe,
    )
    draw_feature(
        c, left_x, row2, col_w,
        "Mülk Değerinde Artış.",
        "Evinize ve işyerinize değer katan akıllı bir yatırım.",
        draw_icon_chart,
    )
    draw_feature(
        c, right_x, row2, col_w,
        "Enerji Bağımsızlığı.",
        "Şebeke kesintilerinden etkilenmeyin (opsiyonel depolama ile).",
        draw_icon_battery,
    )

    # Kısa CTA — alt boşluğu dengeler, güvenli alanda kalır
    cta_y = OY + 28 * mm
    c.setFillColor(NAVY)
    c.setFont("Montserrat-Semi", 8.5)
    c.drawCentredString(cx, cta_y, "Ücretsiz keşif ve teklif için hemen iletişime geçin.")
    c.setStrokeColor(GOLD)
    c.setLineWidth(1.4)
    c.line(cx - 28 * mm, cta_y - 3.2 * mm, cx + 28 * mm, cta_y - 3.2 * mm)

    # Footer — bleed'e kadar uzar
    footer_h = 20 * mm
    c.setFillColor(NAVY_DEEP)
    c.rect(OX - BLEED, OY - BLEED, TRIM_W + 2 * BLEED, footer_h + BLEED, stroke=0, fill=1)

    fy = OY + 7.5 * mm
    contacts = [
        ("phone", "+90 536 239 54 01"),
        ("web", "www.egedemirsolar.com"),
        ("mail", "info@egedemirsolar.com"),
    ]
    # Eşit üç sütun
    col = TRIM_W / 3
    for i, (kind, label) in enumerate(contacts):
        mid = OX + col * i + col / 2
        c.setFont("Montserrat-Semi", 7.0)
        tw = c.stringWidth(label, "Montserrat-Semi", 7.0)
        icon_x = mid - tw / 2 - 3.8 * mm
        if kind == "phone":
            c.setStrokeColor(GOLD)
            c.setLineWidth(0.95)
            c.roundRect(icon_x - 1.4 * mm, fy - 0.4 * mm, 2.8 * mm, 4.8 * mm, 0.6 * mm, stroke=1, fill=0)
        elif kind == "web":
            c.setStrokeColor(GOLD)
            c.setLineWidth(0.95)
            c.circle(icon_x, fy + 2.0 * mm, 2.35 * mm, stroke=1, fill=0)
            c.line(icon_x - 2.35 * mm, fy + 2.0 * mm, icon_x + 2.35 * mm, fy + 2.0 * mm)
            c.ellipse(icon_x - 1.0 * mm, fy - 0.35 * mm, icon_x + 1.0 * mm, fy + 4.35 * mm, stroke=1, fill=0)
        else:
            c.setStrokeColor(GOLD)
            c.setLineWidth(0.95)
            c.rect(icon_x - 2.5 * mm, fy - 0.2 * mm, 5.0 * mm, 3.8 * mm, stroke=1, fill=0)
            c.line(icon_x - 2.5 * mm, fy + 3.6 * mm, icon_x, fy + 1.4 * mm)
            c.line(icon_x + 2.5 * mm, fy + 3.6 * mm, icon_x, fy + 1.4 * mm)

        c.setFillColor(WHITE)
        c.setFont("Montserrat-Semi", 7.0)
        c.drawString(mid - tw / 2 + 1.5 * mm, fy + 0.9 * mm, label)

    c.restoreState()
    draw_crop_marks(c)

    c.setFillColor(CMYKColor(0, 0, 0, 0.60))
    c.setFont("Montserrat", 5.2)
    c.drawString(MARK_MARGIN, 3.2 * mm, "A5 148×210 mm  |  Bleed 3 mm  |  CMYK  |  300 DPI  |  Tek yüz el ilanı")
    c.drawRightString(PAGE_W - MARK_MARGIN, 3.2 * mm, "EGE DEMİR SOLAR — MATBAA DOSYASI")

    c.showPage()
    c.save()
    print(f"Wrote {path}")


def build_preview(pdf_path: Path) -> None:
    try:
        import pymupdf as fitz
    except ImportError:
        import fitz  # type: ignore

    doc = fitz.open(str(pdf_path))
    page = doc[0]
    page.get_pixmap(dpi=150).save(str(OUTPUT / "EgeDemirSolar_ElIlani_A5_Onizleme.png"))

    def mm_to_pt(v: float) -> float:
        return v / 25.4 * 72

    clip = fitz.Rect(mm_to_pt(13), mm_to_pt(13), mm_to_pt(161), mm_to_pt(223))
    page.get_pixmap(matrix=fitz.Matrix(300 / 72, 300 / 72), clip=clip).save(
        str(OUTPUT / "EgeDemirSolar_ElIlani_A5_TrimOnizleme.png")
    )
    print("Önizleme PNG'ler yazıldı.")


if __name__ == "__main__":
    out = OUTPUT / "EgeDemirSolar_ElIlani_A5_Baski.pdf"
    build_pdf(out)
    build_preview(out)
