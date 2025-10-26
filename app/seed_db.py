# seed_db.py (root)
from app.mongo_database import engine, SessionLocal, Base
from app import mongo_crud as crud, models
from sqlalchemy.exc import IntegrityError

Base.metadata.create_all(bind=engine)

def get_or_create_user(db, username, role):
    u = crud.get_user_by_username(db, username)
    if not u:
        u = crud.create_user(db, username=username, hashed_password=username, role=role)
    return u

def get_or_create_employee(db, full_name, position=None):
    from sqlalchemy import select
    e = db.execute(select(models.Employee).where(models.Employee.full_name == full_name)).scalar_one_or_none()
    if not e:
        e = crud.create_employee(db, full_name, position)
    return e

def get_or_create_pass(db, number, type_, status, employee_id):
    from sqlalchemy import select
    p = db.execute(select(models.Pass).where(models.Pass.number == number)).scalar_one_or_none()
    if not p:
        p = crud.create_pass(db, number, type_, status, employee_id)
    return p

def run():
    db = SessionLocal()
    try:
        # користувачі
        get_or_create_user(db, "admin", "admin")
        get_or_create_user(db, "user", "user")

        # співробітники
        e1 = get_or_create_employee(db, "Іваненко Іван Іванович", "Інженер")
        e2 = get_or_create_employee(db, "Петренко Петро Петрович", "Охоронець")

        # перепустки
        p1 = get_or_create_pass(db, "A-001", "permanent", "active", e1.id)
        p2 = get_or_create_pass(db, "T-101", "temporary", "active", e2.id)

        # журнал — можна створювати завжди (не унікальне)
        crud.create_log(db, p1.id, "enter", "Ранковий вхід")
        crud.create_log(db, p1.id, "exit",  "Вихід на обід")
        crud.create_log(db, p2.id, "enter", "Тимчасовий доступ")

        # невеликий звіт
        from sqlalchemy import select, func
        emp_cnt = db.execute(select(func.count()).select_from(models.Employee)).scalar()
        pass_cnt = db.execute(select(func.count()).select_from(models.Pass)).scalar()
        log_cnt  = db.execute(select(func.count()).select_from(models.AccessLog)).scalar()
        print(f"✅ Seed готовий: employees={emp_cnt}, passes={pass_cnt}, logs={log_cnt}")
    except IntegrityError as e:
        print("❌ IntegrityError:", e)
    finally:
        db.close()

if __name__ == "__main__":
    run()
