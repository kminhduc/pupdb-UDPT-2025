import os
import sys
import uuid

import requests
from flask import Flask, jsonify, request
from pupdb.core import PupDB

# Nhập cổng chạy cho node phụ (mặc định là 5001)
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 5001

# Địa chỉ node master
MASTER_URL = "http://127.0.0.1:5000"  # thay bằng IP thật của master nếu chạy trên máy khác

# Tạo database riêng cho mỗi node phụ
db_file = f"slave_{PORT}.json"
if not os.path.exists(db_file):
    with open(db_file, "w") as f:
        f.write("{}")  # Khởi tạo file JSON rỗng

db = PupDB(db_file)

app = Flask(__name__)

@app.route("/sync", methods=["POST"])
def sync_data():
    """API nhận dữ liệu từ master để đồng bộ"""
    data = request.json.get("data", {})
    
    for user_id, user_info in data.items():
        db.set(user_id, user_info)

    return jsonify({"message": "Đồng bộ thành công!"}), 200

@app.route("/list_users", methods=["GET"])
def list_users():
    """API lấy danh sách người dùng"""
    users = {user_id: db.get(user_id) for user_id in db.keys()}
    return jsonify(users)

def auto_sync_from_master():
    """Tự động đồng bộ dữ liệu từ master khi khởi động"""
    print("🔄 Đang đồng bộ dữ liệu từ master...")
    response = requests.get(f"{MASTER_URL}/list_users", timeout=5)
    if response.status_code == 200:
            data = response.json()
            for item in data:
                try:
                    record_id = item["_id"]
                    name = item.get("name", "")
                    age = item.get("age", "")
                    db.set(record_id, {"name": name, "age": age})
                except Exception as e:
                    print(f"Lỗi khi xử lý {item}: {e}")
            


if __name__ == "__main__":
    print(f"🔹 Slave node đang chạy trên cổng {PORT}...")
    auto_sync_from_master()  # gọi khi khởi động
    app.run(port=PORT, debug=True)
