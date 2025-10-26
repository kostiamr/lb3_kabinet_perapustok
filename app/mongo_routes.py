from fastapi import APIRouter, Request, Form
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from .mongo_database import get_db
from . import mongo_crud as crud

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

def user(request: Request):
    return {"username": request.cookies.get("username","guest"),
            "role":     request.cookies.get("role","user")}

@router.get("/", response_class=HTMLResponse, tags=["UI"])
def index(request: Request):
    return templates.TemplateResponse("index.html", {"request":request, "user":user(request)})

# -------- Passes ----------
@router.get("/passes", response_class=HTMLResponse, tags=["UI"])
def passes_page(request: Request):
    db = get_db()
    q = (request.query_params.get("q") or "").strip()
    passes = crud.search_passes(db, q) if q else crud.list_passes(db)
    employees = crud.list_employees(db)
    return templates.TemplateResponse("passes.html", {
        "request": request, "passes": passes, "employees": employees, "user": user(request), "q": q
    })

@router.post("/passes/create", response_class=RedirectResponse, tags=["UI"])
def passes_create(number: str = Form(...), type: str = Form(...), status: str = Form(...),
                  employee_id: str | None = Form(None), request: Request=None):
    if user(request)["role"] != "admin":
        return RedirectResponse("/passes", status_code=303)
    crud.create_pass(get_db(), number, type, status, employee_id)
    return RedirectResponse("/passes", status_code=303)

@router.get("/passes/edit/{pid}", response_class=HTMLResponse, tags=["UI"])
def passes_edit(pid: str, request: Request):
    p = crud.get_pass(get_db(), pid)
    if not p: return RedirectResponse("/passes", status_code=303)
    return templates.TemplateResponse("edit_pass.html", {
        "request": request, "pass": p, "employees": crud.list_employees(get_db()), "user": user(request)
    })

@router.post("/passes/update/{pid}", response_class=RedirectResponse, tags=["UI"])
def passes_update(pid: str, number: str = Form(...), type: str = Form(...), status: str = Form(...),
                  employee_id: str | None = Form(None), request: Request=None):
    if user(request)["role"] != "admin":
        return RedirectResponse("/passes", status_code=303)
    crud.update_pass(get_db(), pid, number, type, status, employee_id)
    return RedirectResponse("/passes", status_code=303)

@router.get("/passes/delete/{pid}", response_class=RedirectResponse, tags=["UI"])
def passes_delete(pid: str, request: Request):
    if user(request)["role"] != "admin":
        return RedirectResponse("/passes", status_code=303)
    crud.delete_pass(get_db(), pid)
    return RedirectResponse("/passes", status_code=303)

# -------- Employees ----------
@router.get("/employees", response_class=HTMLResponse, tags=["UI"])
def employees_page(request: Request):
    return templates.TemplateResponse("employees.html", {
        "request": request, "employees": crud.list_employees(get_db()), "user": user(request)
    })

@router.post("/employees/create", response_class=RedirectResponse, tags=["UI"])
def employees_create(full_name: str = Form(...), position: str = Form(""), request: Request=None):
    if user(request)["role"] != "admin":
        return RedirectResponse("/employees", status_code=303)
    crud.create_employee(get_db(), full_name, position)
    return RedirectResponse("/employees", status_code=303)

# -------- Logs ----------
@router.get("/logs", response_class=HTMLResponse, tags=["UI"])
def logs_page(request: Request):
    return templates.TemplateResponse("logs.html", {
        "request": request, "logs": crud.list_logs(get_db()), "passes": crud.list_passes(get_db()), "user": user(request)
    })

@router.post("/logs/create", response_class=RedirectResponse, tags=["UI"])
def logs_create(pass_id: str = Form(...), action: str = Form(...), note: str = Form(""), request: Request=None):
    if user(request)["role"] != "admin":
        return RedirectResponse("/logs", status_code=303)
    crud.create_log(get_db(), pass_id, action, note)
    return RedirectResponse("/logs", status_code=303)

# -------- API: пошук ----------
@router.get("/api/passes/search", tags=["API"])
def api_passes_search(q: str = ""):
    q = (q or "").strip()
    if not q: return []
    return crud.search_passes(get_db(), q)
