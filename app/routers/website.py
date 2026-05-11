import os
import shutil
from uuid import uuid4

from fastapi import APIRouter, Request, Depends, Form, UploadFile, File
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import QuoteRequest

router = APIRouter()


@router.get("/", response_class=HTMLResponse)
def homepage(request: Request):
    return request.app.state.templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "success": request.query_params.get("success"),
            "error": request.query_params.get("error"),
        }
    )


@router.post("/quote-request")
async def submit_quote_request(
    name: str = Form(...),
    business_name: str = Form(None),
    email: str = Form(...),
    phone: str = Form(...),
    service_needed: str = Form(...),
    project_timeline: str = Form(None),
    budget_range: str = Form(None),
    project_description: str = Form(...),
    attachment: UploadFile = File(None),
    db: Session = Depends(get_db),
):
    attachment_filename = None

    if attachment and attachment.filename:
        allowed_extensions = [".pdf", ".doc", ".docx", ".xls", ".xlsx", ".png", ".jpg", ".jpeg"]
        original_name = attachment.filename
        ext = os.path.splitext(original_name)[1].lower()

        if ext not in allowed_extensions:
            return RedirectResponse(
                url="/?error=invalid_file#quote",
                status_code=303
            )

        upload_dir = "app/static/uploads"
        os.makedirs(upload_dir, exist_ok=True)

        safe_filename = f"{uuid4().hex}{ext}"
        file_path = os.path.join(upload_dir, safe_filename)

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(attachment.file, buffer)

        attachment_filename = safe_filename

    quote = QuoteRequest(
        name=name.strip(),
        business_name=business_name.strip() if business_name else None,
        email=email.strip(),
        phone=phone.strip(),
        service_needed=service_needed.strip(),
        project_timeline=project_timeline.strip() if project_timeline else None,
        budget_range=budget_range.strip() if budget_range else None,
        project_description=project_description.strip(),
        attachment_filename=attachment_filename,
    )

    db.add(quote)
    db.commit()

    return RedirectResponse(
        url="/?success=quote_submitted#quote",
        status_code=303
    )