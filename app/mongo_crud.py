from datetime import datetime
from bson import ObjectId
from pymongo.database import Database

# --- Утилита для ObjectId ---
def oid(x):
    if not x:
        return None
    return x if isinstance(x, ObjectId) else ObjectId(x)

# ---------- Users ----------
def get_user_by_username(db: Database, username: str):
    return db.users.find_one({"username": username})

def create_user(db: Database, username: str, hashed_password: str, role: str):
    doc = {"username": username, "hashed_password": hashed_password, "role": role}
    db.users.insert_one(doc)
    return doc

# ---------- Employees ----------
def list_employees(db: Database):
    # Преобразуем _id в строку для шаблонов
    employees = list(db.employees.find().sort("full_name", 1))
    for e in employees:
        e["id"] = str(e["_id"])
    return employees

def get_employee(db: Database, eid: str):
    e = db.employees.find_one({"_id": oid(eid)})
    if e:
        e["id"] = str(e["_id"])
    return e

def create_employee(db: Database, full_name: str, position: str | None = None):
    doc = {"full_name": full_name, "position": position or ""}
    db.employees.insert_one(doc)
    doc["id"] = str(doc.get("_id") or doc["_id"])
    return doc

def update_employee(db: Database, eid: str, full_name: str, position: str | None = None):
    db.employees.update_one({"_id": oid(eid)}, {"$set": {"full_name": full_name, "position": position or ""}})
    return get_employee(db, eid)

def delete_employee(db: Database, eid: str):
    db.employees.delete_one({"_id": oid(eid)})

# ---------- Passes ----------
def list_passes(db: Database):
    pipeline = [
        {"$lookup":{"from":"employees","localField":"employee_id","foreignField":"_id","as":"emp"}},
        {"$addFields":{"employee":{"$arrayElemAt":["$emp",0]}}},
        {"$project":{"emp":0}},
        {"$sort":{"_id":-1}}
    ]
    passes = list(db.passes.aggregate(pipeline))
    for p in passes:
        p["id"] = str(p["_id"])
        if p.get("employee"):
            p["employee"]["id"] = str(p["employee"]["_id"])
    return passes

def get_pass(db: Database, pid: str):
    p = db.passes.find_one({"_id": oid(pid)})
    if p:
        p["id"] = str(p["_id"])
    return p

def create_pass(db: Database, number: str, type_: str, status: str, employee_id: str | None):
    emp_id = oid(employee_id) if employee_id else None
    emp_name = ""
    if emp_id:
        e = db.employees.find_one({"_id": emp_id})
        emp_name = e["full_name"] if e else ""
    doc = {
        "number": number, "type": type_, "status": status,
        "issued_at": datetime.utcnow(),
        "employee_id": emp_id, "employee_name": emp_name
    }
    db.passes.insert_one(doc)
    doc["id"] = str(doc.get("_id") or doc["_id"])
    return doc

def update_pass(db: Database, pid: str, number: str, type_: str, status: str, employee_id: str | None):
    emp_id = oid(employee_id) if employee_id else None
    emp_name = ""
    if emp_id:
        e = db.employees.find_one({"_id": emp_id})
        emp_name = e["full_name"] if e else ""
    db.passes.update_one({"_id": oid(pid)}, {"$set":{
        "number": number, "type": type_, "status": status,
        "employee_id": emp_id, "employee_name": emp_name
    }})
    return get_pass(db, pid)

def delete_pass(db: Database, pid: str):
    db.passes.delete_one({"_id": oid(pid)})

# ---------- Logs ----------
def list_logs(db: Database):
    pipeline = [
        {"$lookup":{"from":"passes","localField":"pass_id","foreignField":"_id","as":"p"}},
        {"$addFields":{"pass":{"$arrayElemAt":["$p",0]}}},
        {"$project":{"p":0}},
        {"$sort":{"timestamp":-1}}
    ]
    logs = list(db.access_logs.aggregate(pipeline))
    for l in logs:
        l["pass_number"] = (l.get("pass") or {}).get("number","")
        l["id"] = str(l["_id"])
        if l.get("pass"):
            l["pass"]["id"] = str(l["pass"]["_id"])
    return logs

def create_log(db: Database, pass_id: str, action: str, note: str | None = None):
    doc = {"pass_id": oid(pass_id), "timestamp": datetime.utcnow(), "action": action, "note": note or ""}
    db.access_logs.insert_one(doc)
    doc["id"] = str(doc["_id"])
    return doc

# ---------- Search ----------
def search_passes(db: Database, q: str):
    # Mongo text search по number + employee_name
    passes = list(db.passes.find({"$text":{"$search": q}}).sort("_id",-1).limit(50))
    for p in passes:
        p["id"] = str(p["_id"])
    return passes