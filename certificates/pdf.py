"""
Генератор PDF-сертификатов через ReportLab.

Простой формат A4-landscape:
    - декоративная рамка (золотая, скруглённая)
    - надпись «Сертификат»
    - ФИО ученика
    - название курса
    - дата выдачи + номер
    - подпись (текстом; картинку-подпись подсунуть через SIGNATURE_IMAGE
      в settings при необходимости)
"""

import io
import os
import re

from django.conf import settings
from django.core.files.base import ContentFile
from django.utils import timezone


_PAREN_PATTERN = re.compile(r'\s*\([^)]*\)\s*')


def _clean_name_for_certificate(raw: str) -> str:
    name = _PAREN_PATTERN.sub(' ', raw or '').strip()
    name = re.sub(r'\s{2,}', ' ', name)
    return name

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

_FONT_REGULAR = 'Helvetica'
_FONT_BOLD = 'Helvetica-Bold'
_FONT_REGISTERED = False


def _ensure_cyrillic_fonts():
    """
    Регистрирует TrueType-шрифты с кириллицей, если найдём.

    Встроенные Helvetica и Times в PDF не содержат кириллицу. Пытаемся
    подхватить системные шрифты. Если ничего не нашли — остаёмся на
    Helvetica: заказчик всё равно сможет поменять шрифты отдельно,
    а мы не падаем.
    """
    global _FONT_REGULAR, _FONT_BOLD, _FONT_REGISTERED
    if _FONT_REGISTERED:
        return

    candidates = [
        (r'C:\Windows\Fonts\arial.ttf', r'C:\Windows\Fonts\arialbd.ttf'),
        (r'C:\Windows\Fonts\tahoma.ttf', r'C:\Windows\Fonts\tahomabd.ttf'),
        ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
         '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'),
        ('/System/Library/Fonts/Supplemental/Arial.ttf',
         '/System/Library/Fonts/Supplemental/Arial Bold.ttf'),
    ]
    for regular, bold in candidates:
        if os.path.exists(regular) and os.path.exists(bold):
            try:
                pdfmetrics.registerFont(TTFont('AppFontRegular', regular))
                pdfmetrics.registerFont(TTFont('AppFontBold', bold))
                _FONT_REGULAR = 'AppFontRegular'
                _FONT_BOLD = 'AppFontBold'
                _FONT_REGISTERED = True
                return
            except Exception:
                continue

    _FONT_REGISTERED = True


def render_certificate_pdf(certificate) -> bytes:
    """Возвращает байты PDF-файла сертификата."""
    _ensure_cyrillic_fonts()

    user = certificate.user_course.user
    course = certificate.user_course.course
    full_name = _clean_name_for_certificate(
        user.full_name or user.email or user.username
    )

    buffer = io.BytesIO()
    page_size = landscape(A4)
    width, height = page_size
    c = canvas.Canvas(buffer, pagesize=page_size)

    gold = colors.HexColor('#CE9D52')
    dark = colors.HexColor('#1A1A1A')
    grey = colors.HexColor('#666666')

    margin = 14 * mm
    c.setStrokeColor(gold)
    c.setLineWidth(3)
    c.roundRect(margin, margin, width - 2 * margin, height - 2 * margin, 10)

    inner = 22 * mm
    c.setLineWidth(0.8)
    c.roundRect(inner, inner, width - 2 * inner, height - 2 * inner, 6)

    c.setFillColor(gold)
    c.setFont(_FONT_BOLD, 14)
    c.drawCentredString(width / 2, height - 40 * mm, 'BEAUTY SCHOOL')

    c.setFillColor(dark)
    c.setFont(_FONT_BOLD, 54)
    c.drawCentredString(width / 2, height - 70 * mm, 'СЕРТИФИКАТ')

    c.setFillColor(grey)
    c.setFont(_FONT_REGULAR, 14)
    c.drawCentredString(width / 2, height - 82 * mm, 'о прохождении курса')

    c.setFillColor(dark)
    c.setFont(_FONT_BOLD, 30)
    c.drawCentredString(width / 2, height - 110 * mm, full_name)

    c.setStrokeColor(gold)
    c.setLineWidth(1)
    line_half_width = 85 * mm
    c.line(
        width / 2 - line_half_width, height - 114 * mm,
        width / 2 + line_half_width, height - 114 * mm,
    )

    c.setFillColor(grey)
    c.setFont(_FONT_REGULAR, 14)
    c.drawCentredString(width / 2, height - 124 * mm, 'успешно освоил(-а) программу')

    c.setFillColor(dark)
    c.setFont(_FONT_BOLD, 20)
    c.drawCentredString(width / 2, height - 138 * mm, f'«{course.title}»')

    c.setFillColor(grey)
    c.setFont(_FONT_REGULAR, 12)
    if course.duration_hours:
        c.drawCentredString(
            width / 2,
            height - 148 * mm,
            f'Длительность программы: {course.duration_hours} ак. часов',
        )

    date_str = timezone.localtime(certificate.issued_at).strftime('%d.%m.%Y')

    c.setFillColor(dark)
    c.setFont(_FONT_BOLD, 12)
    c.drawString(inner + 15 * mm, inner + 22 * mm, 'Дата выдачи')
    c.setFont(_FONT_REGULAR, 12)
    c.drawString(inner + 15 * mm, inner + 16 * mm, date_str)

    c.setFont(_FONT_BOLD, 12)
    c.drawRightString(width - inner - 15 * mm, inner + 22 * mm, 'Номер сертификата')
    c.setFont(_FONT_REGULAR, 12)
    c.drawRightString(width - inner - 15 * mm, inner + 16 * mm, certificate.number)

    c.setStrokeColor(dark)
    c.setLineWidth(0.6)
    signature_center = width / 2
    c.line(signature_center - 40 * mm, inner + 26 * mm, signature_center + 40 * mm, inner + 26 * mm)
    c.setFont(_FONT_REGULAR, 10)
    c.setFillColor(grey)
    c.drawCentredString(signature_center, inner + 20 * mm, 'Директор центра')

    c.showPage()
    c.save()
    return buffer.getvalue()


def build_certificate_file(certificate):
    """Генерирует PDF и сохраняет его в `certificate.pdf_file`."""
    pdf_bytes = render_certificate_pdf(certificate)
    filename = f'{certificate.number}.pdf'
    certificate.pdf_file.save(filename, ContentFile(pdf_bytes), save=True)
    return certificate
