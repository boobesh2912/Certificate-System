from pydantic import BaseModel
from typing import Literal


class CertificateCreate(BaseModel):
    student_name: str
    course_name: str
    batch: str
    issued_date: str
    course_type: Literal["technical", "behavioral"] | None = None


class CertificateVerification(BaseModel):
    valid: bool
    student_name: str
    course_name: str
    batch: str
    issued_date: str
    course_type: Literal["technical", "behavioral"]
