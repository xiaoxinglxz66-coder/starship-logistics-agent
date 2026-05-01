import os
import json
import random
import time

DB_ORDERS_FILE = "database_orders.json"
DB_TICKETS_FILE = "database_tickets.json"
DB_PENDING_FILE = "database_pending.json"

def init_db():
    """初始化数据库文件，如果不存在则创建空的 JSON"""
    for db_file in [DB_ORDERS_FILE, DB_TICKETS_FILE, DB_PENDING_FILE]:
        if not os.path.exists(db_file):
            with open(db_file, "w", encoding="utf-8") as f:
                json.dump({}, f)

def read_db(file_path):
    if not os.path.exists(file_path):
        return {}
    with open(file_path, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {}

def write_db(file_path, data):
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def place_order_in_db(item_name: str, buyer_name: str) -> str:
    order_id = f"ORD-{random.randint(100000, 999999)}"
    orders_db = read_db(DB_ORDERS_FILE)
    orders_db[order_id] = {"item": item_name, "buyer": buyer_name, "status": "运输中"}
    write_db(DB_ORDERS_FILE, orders_db)
    return order_id

def add_pending_ticket(order_id: str, issue: str) -> str:
    """AI 将工单写入待审批队列"""
    pending_db = read_db(DB_PENDING_FILE)
    ticket_id = f"TKT-{int(time.time())}"
    pending_db[ticket_id] = {"order_id": order_id, "issue": issue, "status": "🔴 挂起_等待主管审批"}
    write_db(DB_PENDING_FILE, pending_db)
    return ticket_id

# 初始化执行
init_db()