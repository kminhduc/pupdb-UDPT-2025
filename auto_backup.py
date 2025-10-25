import os
import shutil
import time
from datetime import datetime
import threading

# Thư mục lưu trữ backup
BACKUP_DIR = "backups"
DB_FILE = "users.json"
INTERVAL = 60  # Thời gian giữa các lần backup (tính bằng giây)

# Đảm bảo thư mục backup tồn tại
if not os.path.exists(BACKUP_DIR):
    os.makedirs(BACKUP_DIR)

def backup_data():
    """Tạo bản sao lưu dữ liệu từ users.json"""
    if os.path.exists(DB_FILE):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = os.path.join(BACKUP_DIR, f"backup_{timestamp}.json")
        shutil.copy(DB_FILE, backup_file)
        print(f"✅ Đã tạo bản sao lưu: {backup_file}")
    else:
        print("❌ Không tìm thấy file users.json để sao lưu!")

def start_backup():
    """Chạy backup tự động trong luồng riêng."""
    def backup_loop():
        print("🔹 Bắt đầu tự động sao lưu dữ liệu... 🔹")
        while True:
            backup_data()
            time.sleep(INTERVAL)
    
    backup_thread = threading.Thread(target=backup_loop, daemon=True)
    backup_thread.start()
