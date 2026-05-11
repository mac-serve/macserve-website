from sqlalchemy import Column, Integer, String, Text, DateTime
from datetime import datetime
from .database import Base


class QuoteRequest(Base):
    __tablename__ = "quote_requests"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(255), nullable=False)
    business_name = Column(String(255), nullable=True)
    email = Column(String(255), nullable=False)
    phone = Column(String(50), nullable=False)

    service_needed = Column(String(255), nullable=False)
    project_timeline = Column(String(100), nullable=True)
    budget_range = Column(String(100), nullable=True)

    project_description = Column(Text, nullable=False)
    attachment_filename = Column(String(255), nullable=True)

    status = Column(String(50), default="new")
    created_at = Column(DateTime, default=datetime.utcnow)