import os
import uuid

import requests
from flask import Flask, jsonify, request

from pup import add_user as pup_add_user
from pup import db
from pup import delete_user as pup_delete_user
from pup import find_user as pup_find_user
from pup import list_users as pup_list_users

app = Flask(__name__)

# Danh sách các node phụ (mô phỏng trên localhost)
SLAVE_NODES = ["http://127.0.0.1:5001", "http://127.0.0.1:5002"]

def sync_data():
    """ Gửi dữ liệu hiện tại đến các node phụ """
    users = {user_id: db.get(user_id) for user_id in db.keys()} #chi gui du lieu cua uuid duoc xu ly (them/xoa)
    for node in SLAVE_NODES:
        try:
            response = requests.post(f"{node}/sync", json={"data": users})
            if response.status_code == 200:
                print(f"Đồng bộ thành công với {node}")
            else:
                print(f"Lỗi đồng bộ với {node}: {response.text}")
        except requests.exceptions.RequestException:
            print(f"Không thể kết nối với {node}")

@app.route("/add_user", methods=["POST"])
def api_add_user():
    """ API thêm người dùng """
    data = request.json
    user_id = str(uuid.uuid4())
    db.set(user_id, {"name": data["name"], "age": data["age"]})
    sync_data()
    return jsonify({"message": "Người dùng đã được thêm!", "user_id": user_id})

@app.route("/list_users", methods=["GET"])
def api_list_users():
    """ API lấy danh sách người dùng """
    users = pup_list_users()
    return jsonify(users)

@app.route("/find_user", methods=["GET"])
def api_find_user():
    """ API tìm người dùng theo tên """
    name = request.args.get("name")
    users = pup_find_user(name)
    return jsonify(users)

@app.route("/delete_user", methods=["DELETE"])
def api_delete_user():
    """ API xóa người dùng theo ID """
    user_id = request.json.get("user_id")
    if user_id:
        pup_delete_user(user_id)
        sync_data()
        return jsonify({"message": f"Người dùng {user_id} đã bị xóa."})
    return jsonify({"error": "Vui lòng cung cấp user_id"}), 400

@app.route("/sync", methods=["POST"])
def api_sync():
    """ API nhận dữ liệu từ Master để đồng bộ """
    data = request.json["data"]
    for user_id, user_data in data.items():
        db.set(user_id, user_data)
    return jsonify({"message": "Đồng bộ thành công!"})

if __name__ == "__main__":
    import threading

    import auto_backup

    # Có thể có nhiều master và nhiều slave tùy vào set up
    # Chạy auto_backup trong một luồng riêng biệt
    # Auto backup sau mot khoang thoi gian nhat dinh
    backup_thread = threading.Thread(target=auto_backup.start_backup, daemon=True)
    backup_thread.start()

    # Chạy Flask server
    app.run(port=5000, debug=True)

