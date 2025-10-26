from fastapi import APIRouter, Request, Form
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from .mongo_database import get_db
from . import mongo_crud as crud

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

def current_user(request: Request):
    return {
        "username": request.cookies.get("username", "guest"),
        "role":     request.cookies.get("role", "user"),
    }

@router.get("/login", response_class=HTMLResponse, tags=["UI"])
def login_form(request: Request):
    return templates.TemplateResponse("login.html", {"request": request, "user": current_user(request)})

@router.post("/login", response_class=RedirectResponse, tags=["UI"])
def login(username: str = Form(...), password: str = Form(...)):
    db = get_db()
    user = crud.get_user_by_username(db, username)
    if not user:
        role = "admin" if username.lower() == "admin" else "user"
        crud.create_user(db, username=username, hashed_password=password, role=role)
        user = crud.get_user_by_username(db, username)
    resp = RedirectResponse("/passes", status_code=303)
    resp.set_cookie("username", user["username"])
    resp.set_cookie("role", user["role"])
    return resp

@router.get("/logout", response_class=RedirectResponse, tags=["UI"])
def logout():
    resp = RedirectResponse("/login", status_code=303)
    resp.delete_cookie("username"); resp.delete_cookie("role")
    return resp
