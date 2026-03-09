from datetime import datetime
import uuid

from sqlalchemy import Boolean, Column, DateTime, String

from database import Base


class Certificate(Base):
    __tablename__ = "certificates"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    student_name = Column(String, nullable=False)
    course_name = Column(String, nullable=False)
    batch = Column(String, nullable=False)
    issued_date = Column(String, nullable=False)
    is_valid = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
