import os
import uuid
from pupdb.core import PupDB

# Kiểm tra nếu file chưa tồn tại, tạo file rỗng
db_file = "users.json"
if not os.path.exists(db_file):
    with open(db_file, "w") as f:
        f.write("{}")  # Khởi tạo file JSON rỗng

# Khởi tạo database sử dụng PupDB
db = PupDB(db_file)

def add_user():
    name = input("Nhập tên: ")
    age = input("Nhập tuổi: ")
    user_id = str(uuid.uuid4())  # Tạo ID duy nhất
    db.set(user_id, {"name": name, "age": age})  # Lưu vào database
    print(f"Đã thêm {name} với ID {user_id} vào danh sách.")


def list_users():
    user_list = []  # Danh sách chứa thông tin người dùng

    for user_id in db.keys():  # Lấy danh sách tất cả ID
        user = db.get(user_id)  # Lấy thông tin user theo ID
        user_list.append({"_id": user_id, "name": user["name"], "age": user["age"]})

    return user_list  # Trả về danh sách user


def find_user(name):
    matched_users = []  # Danh sách user trùng tên
    for user_id in db.keys():  # Lấy danh sách tất cả ID
        user = db.get(user_id)  # Lấy thông tin user theo ID
        if user["name"].lower() == name.lower():  # So sánh không phân biệt hoa/thường
            matched_users.append({"_id": user_id, "name": user["name"], "age": user["age"]})

    return matched_users  # Trả về danh sách user tìm được

def print_users(users):
    """ Hiển thị danh sách người dùng """
    if users:
        print("\nDanh sách người dùng:")
        for user in users:
            print(f"- ID: {user['_id']}, Tên: {user['name']}, Tuổi: {user['age']}")
    else:
        print("Không có người dùng nào.")

def delete_user():
    user_id = input("Nhập ID cần xóa: ")
    if db.get(user_id):  # Kiểm tra xem ID có tồn tại không
        db.remove(user_id)
        print(f"Đã xóa người dùng có ID {user_id}.")
    else:
        print("Không tìm thấy người dùng.")

def main():
    while True:
        print("\nMenu:")
        print("1. Thêm người dùng")
        print("2. Hiển thị danh sách")
        print("3. Tìm kiếm người dùng")
        print("4. Xóa người dùng theo ID")
        print("5. Thoát")
        
        choice = input("Chọn: ")
        if choice == "1":
            add_user()
        elif choice == "2":
            users = list_users()
            print_users(users)
        elif choice == "3":
            name = input("Nhập tên người dùng muốn tìm: ")
            users = find_user(name)
            print_users(users)
        elif choice == "4":
            delete_user()
        elif choice == "5":
            print("Thoát chương trình.")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng thử lại!")

if __name__ == "__main__":
    main()
