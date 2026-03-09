import os
from pathlib import Path

import qrcode
from dotenv import load_dotenv
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfgen import canvas

load_dotenv()

CERTIFICATES_DIR = Path("certificates")
PRIMARY_BLUE = (0.0, 0.22, 0.45)
MID_GRAY = (0.36, 0.36, 0.36)
LIGHT_GRAY = (0.63, 0.63, 0.63)
TEMPLATE_STYLES = {
    "technical": {
        "accent": (0.0, 0.74, 0.84),
        "track": "TECHNICAL LEARNING TRACK",
        "completion_line": "for successful completion of the technical training program",
        "appreciation": "Your technical rigor, analytical thinking, and practical execution are highly appreciated.",
    },
    "behavioral": {
        "accent": (0.93, 0.58, 0.12),
        "track": "BEHAVIORAL DEVELOPMENT TRACK",
        "completion_line": "for outstanding participation in the behavioral development program",
        "appreciation": "Your collaboration, communication, and professional conduct are sincerely appreciated.",
    },
}


def normalize_course_type(course_type: str | None, course_name: str) -> str:
    if course_type in TEMPLATE_STYLES:
        return course_type

    behavioral_keywords = {
        "behavior",
        "behaviour",
        "communication",
        "leadership",
        "soft skill",
        "team",
        "collaboration",
        "presentation",
        "interpersonal",
        "emotional",
    }
    normalized_name = course_name.lower()
    if any(keyword in normalized_name for keyword in behavioral_keywords):
        return "behavioral"
    return "technical"


def fit_font_size(
    c: canvas.Canvas,
    text: str,
    font_name: str,
    max_width: float,
    start_size: int,
    min_size: int,
) -> int:
    size = start_size
    while size > min_size and c.stringWidth(text, font_name, size) > max_width:
        size -= 1
    return size


def wrap_text(
    c: canvas.Canvas,
    text: str,
    font_name: str,
    font_size: int,
    max_width: float,
) -> list[str]:
    words = text.split()
    if not words:
        return []

    lines: list[str] = []
    current_line = words[0]

    for word in words[1:]:
        candidate = f"{current_line} {word}"
        if c.stringWidth(candidate, font_name, font_size) <= max_width:
            current_line = candidate
        else:
            lines.append(current_line)
            current_line = word

    lines.append(current_line)
    return lines


def draw_wrapped_text(
    c: canvas.Canvas,
    text: str,
    x: float,
    y: float,
    font_name: str,
    font_size: int,
    max_width: float,
    line_height: float,
) -> float:
    lines = wrap_text(c, text, font_name, font_size, max_width)
    c.setFont(font_name, font_size)
    current_y = y

    for line in lines:
        c.drawString(x, current_y, line)
        current_y -= line_height

    return current_y


def generate_certificate_pdf(
    cert_id: str,
    student_name: str,
    course_name: str,
    batch: str,
    issued_date: str,
    course_type: str | None = None,
) -> str:
    CERTIFICATES_DIR.mkdir(parents=True, exist_ok=True)

    resolved_type = normalize_course_type(course_type=course_type, course_name=course_name)
    style = TEMPLATE_STYLES[resolved_type]
    accent_color = style["accent"]

    filepath = CERTIFICATES_DIR / f"{cert_id}.pdf"
    qr_path = CERTIFICATES_DIR / f"{cert_id}_qr.png"

    verify_base_url = os.getenv("VERIFY_BASE_URL", "http://localhost:8000").rstrip("/")
    verify_url = f"{verify_base_url}/verify/{cert_id}"
    qrcode.make(verify_url).save(qr_path)

    page_width, page_height = landscape(A4)
    c = canvas.Canvas(str(filepath), pagesize=(page_width, page_height))

    sidebar_width = 215
    content_left = sidebar_width + 28
    content_right = page_width - 36
    content_width = content_right - content_left

    try:
        c.setFillColorRGB(1, 1, 1)
        c.rect(0, 0, page_width, page_height, fill=1, stroke=0)

        c.setFillColorRGB(*PRIMARY_BLUE)
        c.rect(0, 0, sidebar_width, page_height, fill=1, stroke=0)

        c.setFillColorRGB(*accent_color)
        c.rect(sidebar_width - 7, 0, 7, page_height, fill=1, stroke=0)

        c.setFillColorRGB(1, 1, 1)
        c.setFont("Helvetica-Bold", 24)
        c.drawCentredString(sidebar_width / 2, page_height - 90, "HEXAWARE")

        c.setFont("Helvetica-Bold", 13)
        c.drawCentredString(sidebar_width / 2, page_height - 112, "TECHNOLOGIES")

        c.setFont("Helvetica", 11)
        c.drawCentredString(sidebar_width / 2, page_height - 148, "Learning & Development")

        c.setFillColorRGB(*accent_color)
        c.setFont("Helvetica-Bold", 10)
        c.drawCentredString(sidebar_width / 2, page_height - 178, style["track"])

        c.setFillColorRGB(*accent_color)
        c.rect(content_left - 10, page_height - 56, content_width + 10, 8, fill=1, stroke=0)

        c.setFillColorRGB(*PRIMARY_BLUE)
        c.setFont("Helvetica-Bold", 12)
        c.drawString(content_left, page_height - 80, "CERTIFICATE OF COMPLETION")

        c.setStrokeColorRGB(*accent_color)
        c.setLineWidth(1.7)
        c.line(content_left, page_height - 84, content_left + 265, page_height - 84)

        c.setFillColorRGB(*MID_GRAY)
        c.setFont("Helvetica", 12)
        c.drawString(content_left, page_height - 118, "This is to certify that")

        student_font_size = fit_font_size(
            c=c,
            text=student_name,
            font_name="Helvetica-Bold",
            max_width=content_width,
            start_size=33,
            min_size=22,
        )
        c.setFillColorRGB(*PRIMARY_BLUE)
        c.setFont("Helvetica-Bold", student_font_size)
        c.drawString(content_left, page_height - 162, student_name)

        name_width = c.stringWidth(student_name, "Helvetica-Bold", student_font_size)
        c.setStrokeColorRGB(*accent_color)
        c.setLineWidth(1.3)
        c.line(content_left, page_height - 168, min(content_left + name_width + 6, content_right), page_height - 168)

        c.setFillColorRGB(*MID_GRAY)
        c.setFont("Helvetica", 11)
        c.drawString(content_left, page_height - 198, style["completion_line"])

        course_font_size = fit_font_size(
            c=c,
            text=course_name,
            font_name="Helvetica-Bold",
            max_width=content_width,
            start_size=23,
            min_size=15,
        )
        c.setFillColorRGB(*accent_color)
        c.setFont("Helvetica-Bold", course_font_size)
        c.drawString(content_left, page_height - 232, course_name)

        c.setStrokeColorRGB(0.87, 0.87, 0.87)
        c.setLineWidth(1)
        c.line(content_left, page_height - 246, content_right, page_height - 246)

        appreciation_box_top = page_height - 270
        appreciation_box_height = 84
        c.setStrokeColorRGB(*accent_color)
        c.setLineWidth(1)
        c.rect(content_left, appreciation_box_top - appreciation_box_height, content_width, appreciation_box_height, fill=0)

        c.setFillColorRGB(*PRIMARY_BLUE)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(content_left + 10, appreciation_box_top - 20, "Appreciation Message")

        c.setFillColorRGB(*MID_GRAY)
        draw_wrapped_text(
            c=c,
            text=style["appreciation"],
            x=content_left + 10,
            y=appreciation_box_top - 40,
            font_name="Helvetica",
            font_size=10,
            max_width=content_width - 20,
            line_height=14,
        )

        c.setFillColorRGB(*MID_GRAY)
        c.setFont("Helvetica", 10)
        c.drawString(content_left, 118, f"Batch: {batch}")
        c.drawString(content_left + 180, 118, f"Date Issued: {issued_date}")

        c.setFillColorRGB(*LIGHT_GRAY)
        c.setFont("Helvetica", 8)
        c.drawString(content_left, 100, f"Certificate ID: {cert_id}")

        c.setStrokeColorRGB(0.35, 0.35, 0.35)
        c.setLineWidth(1)
        c.line(content_left, 88, content_left + 190, 88)

        c.setFillColorRGB(*PRIMARY_BLUE)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(content_left, 72, "Authorized Signatory")

        c.setFillColorRGB(*MID_GRAY)
        c.setFont("Helvetica", 9)
        c.drawString(content_left, 58, "Learning & Development | Hexaware Technologies")

        c.drawImage(str(qr_path), page_width - 142, 28, width=100, height=100)
        c.setFillColorRGB(*MID_GRAY)
        c.setFont("Helvetica", 8)
        c.drawCentredString(page_width - 92, 20, "Scan to verify")

        c.save()
        return str(filepath)
    finally:
        if qr_path.exists():
            qr_path.unlink()
