from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from .mongo_database import init_indexes, router_dbinfo
from .auth_mongo import router as auth_router
from .mongo_routes import router as app_router

app = FastAPI(
    title="Кабінет перепусток — MongoDB (ЛР№3)",
    description=("Варіант 28. Міграція на MongoDB (pymongo). "
                 "CRUD + ролі + повнотекстовий пошук."),
    version="3.0.0",
    contact={"name": "Martsyniuk Kostiantyn", "email": "student@example.com"},
    openapi_tags=[{"name":"UI","description":"HTML-сторінки"},
                  {"name":"API","description":"JSON REST"}]
)

# індекси Mongo
init_indexes()

# статика + маршрути
app.mount("/static", StaticFiles(directory="app/static"), name="static")
app.include_router(router_dbinfo)
app.include_router(auth_router)
app.include_router(app_router)
