# 🛒 BanHang POS — Hệ thống Quản lý Bán hàng Django + SQL Server

<div align="center">

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)
![Django](https://img.shields.io/badge/Django-5.2-green?logo=django)
![SQL Server](https://img.shields.io/badge/SQL%20Server-2016%2B-red?logo=microsoftsqlserver)
![License](https://img.shields.io/badge/License-Academic-lightgrey)

</div>

---

## 👤 Chủ sở hữu

| **Chủ sở hữu** | Bùi Quang Huy |
| **Email** | buiquanghuy352k5@gmail.com |


---

## 📖 Giới thiệu dự án

**BanHang POS** là ứng dụng web quản lý bán hàng tại quầy *(Point of Sale)* xây dựng bằng **Django 5.2** kết nối trực tiếp với **Microsoft SQL Server** qua `django-mssql-backend` và `pyodbc`.

Toàn bộ logic nghiệp vụ được thực thi **bên trong SQL Server** thông qua Stored Procedures và Triggers — Django chỉ đóng vai trò giao diện web và điều phối luồng dữ liệu.

Dự án cũng tích hợp một **chế độ demo SQL Injection** (UNSAFE mode) để so sánh trực quan với truy vấn tham số hóa an toàn (SAFE mode).

---

## 🎯 Mục tiêu

1. **Thực hành SQL Server nâng cao**
   - Xây dựng và gọi Stored Procedures từ ứng dụng thực tế
   - Sử dụng Triggers để tự động hóa cập nhật tồn kho
   - Viết Function (`fn_TinhTongTienHoaDon`) tính toán trên database

2. **Hiểu kiến trúc Django ↔ SQL Server**
   - Custom Authentication Backend xác thực qua bảng `TaiKhoan`
   - ORM ánh xạ bảng SQL Server (`managed = False`)
   - Gọi raw SQL / Stored Procedure khi ORM không đủ linh hoạt

3. **Bảo mật ứng dụng web**
   - So sánh truy vấn **SAFE** (parameterized) vs **UNSAFE** (string concat)
   - Demo tấn công SQL Injection trực tiếp trên form đăng nhập
   - Mật khẩu băm bằng `HASHBYTES('SHA2_256', ...)` phía SQL Server

4. **Xây dựng POS hoàn chỉnh**
   - Đăng nhập phân quyền (Admin / Nhân viên)
   - Bán hàng, xuất hóa đơn, tra cứu, thống kê theo ngày

---

## ✨ Tính năng chính

| Module | Mô tả |
|---|---|
| 🔐 Đăng nhập | Xác thực qua `TaiKhoan` (SHA2-256) hoặc SQL Server Login |
| 🛒 POS — Bán hàng | Tìm sản phẩm, thêm giỏ hàng, tạo hóa đơn qua Stored Procedure |
| 🧾 Chi tiết Hóa đơn | Xem & in lại hóa đơn bằng `sp_TaoHoaDon` |
| 🔍 Tra cứu Hóa đơn | Tìm theo Mã HĐ hoặc Số điện thoại khách hàng |
| 📜 Lịch sử mua hàng | Xem lịch sử giao dịch khách hàng theo SĐT |
| 📊 Thống kê | Doanh thu theo ngày, xếp hạng theo số lượng / doanh thu |
| 🔎 Truy vấn giao dịch | Lọc đa điều kiện: SĐT, tên KH, mã HĐ, khoảng thời gian |
| 👤 Khách hàng | Tìm kiếm AJAX, thêm mới khách tại quầy |
| ⚠️ Demo SQL Injection | Chế độ UNSAFE minh họa lỗ hổng nối chuỗi SQL |

---

## 🛠️ Hướng dẫn Setup & Chạy Local

### ✅ Yêu cầu phần mềm

Đảm bảo máy tính đã cài đầy đủ các phần mềm sau trước khi bắt đầu:

| Phần mềm | Phiên bản | Link tải |
|---|---|---|
| Python | 3.10 trở lên | https://www.python.org/downloads/ |
| Microsoft SQL Server | 2016 trở lên | https://www.microsoft.com/en-us/sql-server/sql-server-downloads |
| ODBC Driver for SQL Server | 17 hoặc 18 | https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server |
| Git *(tuỳ chọn)* | Mới nhất | https://git-scm.com/ |

---

### 📥 Bước 1 — Tải project về máy

```bash
# Nếu dùng Git
git clone https://github.com/huybuivibecode/The-interface-for-entering-data-into-the-database-functions-like-a-POS-machine.

# Hoặc giải nén thủ công vào thư mục
D:\quantri sql\webapp\
```

---

### 🐍 Bước 2 — Tạo môi trường ảo Python

Mở **Command Prompt** hoặc **PowerShell**, điều hướng vào thư mục project:

```powershell
cd "D:\quantri sql\webapp"

# Tạo môi trường ảo
python -m venv .venv

# Kích hoạt môi trường ảo (Windows)
.venv\Scripts\activate
```

> Sau khi kích hoạt thành công, dòng lệnh sẽ hiển thị `(.venv)` ở đầu.

---

### 📦 Bước 3 — Cài đặt thư viện Python

```powershell
pip install -r requirements.txt
```

Các thư viện sẽ được cài:

```
Django==5.2.1
django-mssql-backend==2.8.1
pyodbc==5.2.0
python-dotenv==1.0.1
```

---

### 🗄️ Bước 4 — Chuẩn bị SQL Server

#### 4.1 Tạo database

Chạy script SQL để tạo database `BanHang_ZorinLab` cùng toàn bộ bảng, Stored Procedures, Triggers, Functions.

```sql
-- Chạy trong SQL Server Management Studio (SSMS)
-- (Dùng file script SQL của dự án)
```

#### 4.2 Tạo SQL Server Login cho ứng dụng

```sql
-- Tạo login
CREATE LOGIN app_user WITH PASSWORD = 'Huybuizz12';
( có thể chỉnh sửa trong settings.py)

-- Gán quyền trên database
USE BanHang_ZorinLab;
CREATE USER app_user FOR LOGIN app_user;
ALTER ROLE db_datareader ADD MEMBER app_user;
ALTER ROLE db_datawriter ADD MEMBER app_user;

-- Cho phép gọi Stored Procedure
GRANT EXECUTE TO app_user;
```

#### 4.3 Kiểm tra kết nối ODBC

Mở **ODBC Data Source Administrator** (tìm trong Start Menu), thêm nguồn dữ liệu mới với:
- Driver: `ODBC Driver 17 for SQL Server`
- Server: `.\HUYBUI` *(hoặc tên instance SQL Server của bạn)*
- Database: `BanHang_ZorinLab`

---

### ⚙️ Bước 5 — Cấu hình kết nối trong Django

Mở file `webapp/settings.py` và chỉnh sửa phần `DATABASES` cho phù hợp với máy bạn:

```python
DATABASES = {
    'default': {
        'ENGINE': 'mssql',
        'NAME': 'BanHang_ZorinLab',        # ← Tên database
        'USER': 'app_user',                 # ← SQL Server Login
        'PASSWORD': 'Huybuizz12',           # ← Mật khẩu (nên dùng .env)
        'HOST': r'.\HUYBUI',               # ← Tên instance SQL Server
        # Ví dụ các HOST thường gặp:
        #   r'.\SQLEXPRESS'  — SQL Server Express mặc định
        #   r'.\MSSQLSERVER' — SQL Server Developer mặc định
        #   r'localhost'     — Kết nối qua TCP
        'PORT': '',
        'OPTIONS': {
            'driver': 'ODBC Driver 17 for SQL Server',
            'extra_params': 'TrustServerCertificate=yes;',
        },
    }
}
```

> **💡 Mẹo:** Để tìm đúng tên instance, mở **SQL Server Configuration Manager** → SQL Server Services → xem tên trong ngoặc đơn, ví dụ `SQL Server (HUYBUI)` → tên instance là `HUYBUI`.

---

### 🔄 Bước 6 — Khởi tạo bảng Django (Migrations)

Django cần tạo một số bảng nội bộ (session, auth...). Chạy:

```powershell
python manage.py migrate
```

> Nếu gặp lỗi kết nối, kiểm tra lại `settings.py` ở Bước 5 và đảm bảo SQL Server đang chạy.

---

### ▶️ Bước 7 — Chạy server

```powershell
python manage.py runserver
```

Mở trình duyệt và truy cập:

```
http://127.0.0.1:8000/
```

---

### 🔑 Đăng nhập lần đầu

Đăng nhập bằng một trong hai cách:

**Cách 1 — Tài khoản trong bảng `TaiKhoan`:**
```sql
-- Thêm tài khoản admin mẫu vào SQL Server
INSERT INTO dbo.TaiKhoan (Username, MatKhau, HoTen, VaiTro, DangHoatDong)
VALUES (
    'admin',
    CONVERT(nvarchar(200), HASHBYTES('SHA2_256', N'Admin@123'), 2),
    N'Quản trị viên',
    'Admin',
    1
);
```
→ Đăng nhập với `admin` / `Admin@123`

**Cách 2 — SQL Server Login trực tiếp:**  
Dùng tên và mật khẩu của bất kỳ SQL Server Login nào có quyền truy cập database.

---

## 📁 Cấu trúc thư mục

```
D:\quantri sql\webapp\
│
├── manage.py                  # Entry point Django
├── requirements.txt           # Thư viện Python
├── README.md                  # Tài liệu này
│
├── webapp/                    # Cấu hình project
│   ├── settings.py            # ⚙️ Kết nối DB, AUTH_BACKENDS
│   ├── urls.py                # URL gốc
│   ├── wsgi.py
│   └── asgi.py
│
└── banhang/                   # App Django chính
    ├── models.py              # Ánh xạ bảng SQL Server
    ├── views.py               # Xử lý logic, gọi Stored Procedures
    ├── urls.py                # Định tuyến URL
    ├── auth_backend.py        # 🔐 Custom Auth (SAFE / UNSAFE)
    ├── admin.py
    └── templates/
        └── banhang/
            ├── login.html
            ├── index.html
            ├── pos.html
            ├── hoa_don.html
            ├── xuat_hoa_don.html
            ├── lich_su.html
            ├── truy_van.html
            └── thong_ke.html
```

---

## 🌐 Danh sách URL

| URL | Chức năng |
|---|---|
| `/` | Trang chủ |
| `/login/` | Đăng nhập |
| `/logout/` | Đăng xuất |
| `/pos/` | Màn hình bán hàng POS |
| `/hoa-don/<id>/` | Chi tiết hóa đơn |
| `/xuat-hoa-don/` | Tra cứu & in hóa đơn |
| `/lich-su/` | Lịch sử mua hàng của khách |
| `/truy-van/` | Truy vấn đa điều kiện |
| `/thong-ke/` | Thống kê bán hàng |
| `/api/tim-sanpham/` | AJAX — Tìm sản phẩm |
| `/api/tim-khachhang/` | AJAX — Tìm khách hàng |
| `/api/them-khachhang/` | AJAX — Thêm khách hàng |

---

## ⚠️ Lưu ý quan trọng

- **Không dùng UNSAFE mode trong môi trường thực tế** — chỉ để demo học tập
- File `settings.py` hiện chứa credentials dạng plain text — nên chuyển sang `.env` khi làm thật
- `DEBUG = True` chỉ dùng khi phát triển local, phải tắt khi deploy production

---

## 📄 Giấy phép

Dự án phục vụ mục đích **học tập nội bộ**. Không sử dụng cho mục đích thương mại.
