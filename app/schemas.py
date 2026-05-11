from pydantic import BaseModel, EmailStr
from typing import Optional


class QuoteRequestCreate(BaseModel):
    name: str
    business_name: Optional[str] = None
    email: EmailStr
    phone: str
    service_needed: str
    project_timeline: Optional[str] = None
    budget_range: Optional[str] = None
    project_description: str