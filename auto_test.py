import os
import subprocess
import time

import requests

MASTER_URL = "http://127.0.0.1:5000"
SLAVE_NODES = ["http://127.0.0.1:5001", "http://127.0.0.1:5002"]
BACKUP_DIR = "backups"

def start_servers():
    print("\n🚀 Đang khởi động Master và Slaves...\n")
    
    master_process = subprocess.Popen(["python", "master.py"])
    slave_processes = [
        subprocess.Popen(["python", "slave.py", "5001"]),
        subprocess.Popen(["python", "slave.py", "5002"]),
    ]
    time.sleep(3)
    return master_process, slave_processes

def test_add_user(): #mo phong qua trinh call API add_user
    user_data = {"name": "VINH", "age": 37}
    response = requests.post(f"{MASTER_URL}/add_user", json=user_data)
    
    if response.status_code == 200:
        print("✅ Thêm người dùng thành công:", response.json())
    else:
        print("❌ Thêm người dùng thất bại:", response.text)

def test_list_users():
    response = requests.get(f"{MASTER_URL}/list_users")
    
    if response.status_code == 200:
        users = response.json()
        print("✅ Danh sách người dùng:", users)
    else:
        print("❌ Lỗi khi lấy danh sách người dùng:", response.text)

def test_slave_sync():
    time.sleep(2)
    for node in SLAVE_NODES:
        response = requests.get(f"{node}/list_users")
        
        if response.status_code == 200:
            print(f"✅ Đồng bộ thành công với {node}: {response.json()}")
        else:
            print(f"❌ Lỗi đồng bộ với {node}: {response.text}")

def test_auto_backup():
    print("\n⏳ Đang kiểm tra hệ thống sao lưu... Chờ 60 giây...\n")
    time.sleep(60)  # Chờ 60 giây để backup chạy
    backups = os.listdir(BACKUP_DIR)
    
    if backups:
        print(f"✅ Sao lưu đã được tạo: {backups[-1]}")
    else:
        print("❌ Không tìm thấy file backup nào!")

if __name__ == "__main__":
    master_proc, slave_procs = start_servers()
    
    try:
        print("\n🔹 Bắt đầu test Master Node 🔹\n")
        test_add_user()
        test_list_users()
        test_slave_sync()
        test_auto_backup()
        print("\n✅ Hoàn thành tất cả bài test! ✅\n")
    
    finally:
        print("\n🛑 Đang dừng các tiến trình...\n")
        master_proc.terminate()
        for proc in slave_procs:
            proc.terminate()
