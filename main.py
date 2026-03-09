import uuid
from html import escape
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from sqlalchemy.orm import Session

from certificate_generator import generate_certificate_pdf, normalize_course_type
from database import Base, engine, get_db
from models import Certificate
from schemas import CertificateCreate

CERTIFICATES_DIR = Path("certificates")

Base.metadata.create_all(bind=engine)
app = FastAPI()


def get_certificate_or_404(cert_id: str, db: Session) -> Certificate:
    certificate = db.query(Certificate).filter(Certificate.id == cert_id).first()
    if certificate is None:
        raise HTTPException(status_code=404, detail="Certificate not found")
    return certificate


@app.post("/certificates/generate")
def generate_certificate(
    data: CertificateCreate,
    db: Session = Depends(get_db),
):
    cert_id = str(uuid.uuid4())
    course_type = normalize_course_type(data.course_type, data.course_name)

    certificate = Certificate(
        id=cert_id,
        student_name=data.student_name,
        course_name=data.course_name,
        batch=data.batch,
        issued_date=data.issued_date,
    )

    db.add(certificate)
    db.commit()

    generate_certificate_pdf(
        cert_id=cert_id,
        student_name=data.student_name,
        course_name=data.course_name,
        batch=data.batch,
        issued_date=data.issued_date,
        course_type=course_type,
    )

    return {
        "cert_id": cert_id,
        "course_type": course_type,
        "download_url": f"/certificates/{cert_id}/download",
        "verify_url": f"/verify/{cert_id}",
        "api_verify_url": f"/api/verify/{cert_id}",
    }


@app.get("/certificates/{cert_id}/download")
def download_certificate(cert_id: str, db: Session = Depends(get_db)):
    get_certificate_or_404(cert_id=cert_id, db=db)

    file_path = CERTIFICATES_DIR / f"{cert_id}.pdf"
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Certificate file not found")

    return FileResponse(
        path=file_path,
        media_type="application/pdf",
        filename="certificate.pdf",
    )


@app.get("/api/verify/{cert_id}")
def verify_certificate_api(cert_id: str, db: Session = Depends(get_db)):
    certificate = db.query(Certificate).filter(Certificate.id == cert_id).first()
    if certificate is None:
        return {"valid": False, "message": "Certificate not found"}

    course_type = normalize_course_type(None, certificate.course_name)
    return {
        "valid": certificate.is_valid,
        "cert_id": certificate.id,
        "student_name": certificate.student_name,
        "course_name": certificate.course_name,
        "course_type": course_type,
        "batch": certificate.batch,
        "issued_date": certificate.issued_date,
    }


@app.get("/verify/{cert_id}", response_class=HTMLResponse)
def verify_certificate_page(cert_id: str, db: Session = Depends(get_db)):
    certificate = db.query(Certificate).filter(Certificate.id == cert_id).first()
    if certificate is None:
        return HTMLResponse(
            content="""
            <html>
              <head><title>Certificate Verification</title></head>
              <body style="font-family:Arial,sans-serif;background:#f8fafc;padding:32px;">
                <div style="max-width:720px;margin:0 auto;background:#fff;padding:28px;border-radius:12px;">
                  <h1 style="margin-top:0;color:#0f172a;">Certificate Not Found</h1>
                  <p style="color:#334155;">The certificate ID is invalid or does not exist.</p>
                </div>
              </body>
            </html>
            """,
            status_code=404,
        )

    course_type = normalize_course_type(None, certificate.course_name)
    valid_text = "Valid" if certificate.is_valid else "Invalid"
    valid_color = "#16a34a" if certificate.is_valid else "#dc2626"
    student_name = escape(certificate.student_name)
    course_name = escape(certificate.course_name)
    batch = escape(certificate.batch)
    issued_date = escape(certificate.issued_date)
    safe_cert_id = escape(certificate.id)

    return HTMLResponse(
        content=f"""
        <html>
          <head><title>Certificate Verification</title></head>
          <body style="font-family:Arial,sans-serif;background:#f1f5f9;padding:32px;">
            <div style="max-width:760px;margin:0 auto;background:#fff;padding:28px;border-radius:12px;box-shadow:0 8px 25px rgba(15,23,42,.08);">
              <h1 style="margin-top:0;color:#0f172a;">Certificate Verification</h1>
              <p style="margin:0 0 16px 0;color:#475569;">Status:
                <strong style="color:{valid_color};">{valid_text}</strong>
              </p>
              <table style="width:100%;border-collapse:collapse;">
                <tr><td style="padding:8px;border-bottom:1px solid #e2e8f0;"><strong>Certificate ID</strong></td><td style="padding:8px;border-bottom:1px solid #e2e8f0;">{safe_cert_id}</td></tr>
                <tr><td style="padding:8px;border-bottom:1px solid #e2e8f0;"><strong>Student Name</strong></td><td style="padding:8px;border-bottom:1px solid #e2e8f0;">{student_name}</td></tr>
                <tr><td style="padding:8px;border-bottom:1px solid #e2e8f0;"><strong>Course Name</strong></td><td style="padding:8px;border-bottom:1px solid #e2e8f0;">{course_name}</td></tr>
                <tr><td style="padding:8px;border-bottom:1px solid #e2e8f0;"><strong>Course Type</strong></td><td style="padding:8px;border-bottom:1px solid #e2e8f0;text-transform:capitalize;">{course_type}</td></tr>
                <tr><td style="padding:8px;border-bottom:1px solid #e2e8f0;"><strong>Batch</strong></td><td style="padding:8px;border-bottom:1px solid #e2e8f0;">{batch}</td></tr>
                <tr><td style="padding:8px;border-bottom:1px solid #e2e8f0;"><strong>Issued Date</strong></td><td style="padding:8px;border-bottom:1px solid #e2e8f0;">{issued_date}</td></tr>
              </table>
            </div>
          </body>
        </html>
        """
    )
