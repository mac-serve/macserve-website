from fastapi import APIRouter, Request, Depends, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse, FileResponse
from sqlalchemy.orm import Session
from pathlib import Path

from app.database import get_db
from app.models import QuoteRequest

router = APIRouter(prefix="/admin", tags=["Admin"])


ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "Admin123!"


def is_logged_in(request: Request):
    return request.cookies.get("macserve_admin") == "yes"


@router.get("/login", response_class=HTMLResponse)
def admin_login_page(request: Request):
    return request.app.state.templates.TemplateResponse(
        request=request,
        name="admin_login.html",
        context={"error": request.query_params.get("error")}
    )


@router.post("/login")
def admin_login(username: str = Form(...), password: str = Form(...)):
    if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
        response = RedirectResponse(url="/admin/quotes", status_code=303)
        response.set_cookie(
            key="macserve_admin",
            value="yes",
            httponly=True,
            max_age=60 * 60 * 8
        )
        return response

    return RedirectResponse(url="/admin/login?error=invalid", status_code=303)


@router.get("/logout")
def admin_logout():
    response = RedirectResponse(url="/admin/login", status_code=303)
    response.delete_cookie("macserve_admin")
    return response


@router.get("/quotes", response_class=HTMLResponse)
def admin_quotes(request: Request, db: Session = Depends(get_db)):
    if not is_logged_in(request):
        return RedirectResponse(url="/admin/login", status_code=303)

    quotes = db.query(QuoteRequest).order_by(QuoteRequest.created_at.desc()).all()

    return request.app.state.templates.TemplateResponse(
        request=request,
        name="admin_quotes.html",
        context={"quotes": quotes}
    )


@router.get("/quotes/{quote_id}", response_class=HTMLResponse)
def admin_quote_detail(quote_id: int, request: Request, db: Session = Depends(get_db)):
    if not is_logged_in(request):
        return RedirectResponse(url="/admin/login", status_code=303)

    quote = db.query(QuoteRequest).filter(QuoteRequest.id == quote_id).first()

    if not quote:
        raise HTTPException(status_code=404, detail="Quote request not found")

    return request.app.state.templates.TemplateResponse(
        request=request,
        name="admin_quote_detail.html",
        context={"quote": quote}
    )


@router.post("/quotes/{quote_id}/status")
def update_quote_status(
    quote_id: int,
    status: str = Form(...),
    request: Request = None,
    db: Session = Depends(get_db)
):
    if not is_logged_in(request):
        return RedirectResponse(url="/admin/login", status_code=303)

    quote = db.query(QuoteRequest).filter(QuoteRequest.id == quote_id).first()

    if not quote:
        raise HTTPException(status_code=404, detail="Quote request not found")

    allowed_statuses = ["new", "reviewing", "contacted", "quoted", "closed"]
    if status not in allowed_statuses:
        status = "new"

    quote.status = status
    db.commit()

    return RedirectResponse(url=f"/admin/quotes/{quote_id}", status_code=303)


@router.get("/uploads/{filename}")
def download_upload(filename: str, request: Request):
    if not is_logged_in(request):
        return RedirectResponse(url="/admin/login", status_code=303)

    upload_path = Path("app/static/uploads") / filename

    if not upload_path.exists():
        raise HTTPException(status_code=404, detail="File not found")

    return FileResponse(path=upload_path, filename=filename)