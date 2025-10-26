from dotenv import load_dotenv; load_dotenv()
import os
from pymongo import MongoClient, ASCENDING, TEXT

MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")
MONGO_DB  = os.getenv("MONGO_DB",  "kp_mongo")

_client = MongoClient(MONGO_URL)
db = _client[MONGO_DB]

def get_db():
    return db

def init_indexes():
    # працівники — текстовий індекс по ПІБ
    db.employees.create_index([("full_name", TEXT)], name="emp_text", default_language="none")
    db.employees.create_index([("full_name", ASCENDING)], name="emp_name")

    # перепустки — номер + кешоване ім’я працівника (для text search)
    db.passes.create_index([("number", TEXT), ("employee_name", TEXT)], name="pass_text", default_language="none")
    db.passes.create_index([("number", ASCENDING)], name="pass_number")
    db.passes.create_index([("employee_id", ASCENDING)], name="pass_emp_fk")

    # журнал
    db.access_logs.create_index([("pass_id", ASCENDING), ("timestamp", ASCENDING)], name="log_pass_ts")
