"""
Authentication Backend hỗ trợ 3 chế độ:
  1. UNSAFE  → Nối chuỗi SQL trực tiếp (DEMO bị SQL Injection)
  2. SAFE    → Xác thực 2 nguồn:
               a) Bảng TaiKhoan (parameterized query / EXEC proc)
               b) SQL Server Login (pyodbc.connect) nếu TaiKhoan không có
"""

import pyodbc
from django.conf import settings
from django.db import connection
from django.contrib.auth.models import User
from django.contrib.auth.backends import BaseBackend


class SQLServerAuthBackend(BaseBackend):

    def authenticate(self, request, username=None, password=None):
        if not username or not password:
            return None

        # Lấy chế độ từ form login
        mode = 'safe'
        if request and hasattr(request, 'POST'):
            mode = request.POST.get('security_mode', 'safe')

        try:
            if mode == 'unsafe':
                # ============================================================
                # ❌ KHÔNG AN TOÀN — NỐI CHUỖI (demo SQL Injection)
                # ============================================================
                result = self._auth_unsafe(username, password)
                if result is not None:
                    return result
                # Không tìm trong TaiKhoan → thử SQL Server Login
                return self._auth_sql_login(username, password)
            else:
                # ============================================================
                # ✅ AN TOÀN — Thử TaiKhoan trước, rồi SQL Server Login
                # ============================================================
                result = self._auth_tai_khoan(username, password)
                if result is not None:
                    return result
                # Không tìm trong TaiKhoan → thử SQL Server Login
                return self._auth_sql_login(username, password)
        except Exception:
            return None

    # ------------------------------------------------------------------
    # ❌ Chế độ UNSAFE: nối chuỗi → dễ bị injection
    # ------------------------------------------------------------------
    def _auth_unsafe(self, username, password):
        with connection.cursor() as cursor:
            sql = (
                f"SELECT TaiKhoanId, Username, HoTen, VaiTro "
                f"FROM dbo.TaiKhoan "
                f"WHERE Username = N'{username}' "
                f"AND MatKhau = CONVERT(nvarchar(200), HASHBYTES('SHA2_256', N'{password}'), 2) "
                f"AND DangHoatDong = 1"
            )
            cursor.execute(sql)
            row = cursor.fetchone()

        if row is None:
            return None
        return self._get_or_create_user(row[1], row[2], row[3])

    # ------------------------------------------------------------------
    # ✅ Xác thực từ bảng TaiKhoan (parameterized query)
    # ------------------------------------------------------------------
    def _auth_tai_khoan(self, username, password):
        try:
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT TaiKhoanId, Username, HoTen, VaiTro
                    FROM dbo.TaiKhoan
                    WHERE Username = %s 
                      AND MatKhau = CONVERT(nvarchar(200), HASHBYTES('SHA2_256', %s), 2)
                      AND DangHoatDong = 1
                """, [username, password])
                row = cursor.fetchone()

            if row is None:
                return None
            return self._get_or_create_user(row[1], row[2], row[3])
        except Exception:
            return None

    # ------------------------------------------------------------------
    # ✅ Xác thực từ SQL Server Security Login (pyodbc.connect)
    # ------------------------------------------------------------------
    def _auth_sql_login(self, username, password):
        db_settings = settings.DATABASES['default']
        host = db_settings.get('HOST', r'.\HUYBUI')
        db_name = db_settings.get('NAME', 'BanHang_ZorinLab')
        driver = db_settings['OPTIONS'].get('driver', 'ODBC Driver 17 for SQL Server')

        conn_str = (
            f"DRIVER={{{driver}}};"
            f"SERVER={host};"
            f"DATABASE={db_name};"
            f"UID={username};"
            f"PWD={password};"
            f"TrustServerCertificate=yes;"
        )

        try:
            conn = pyodbc.connect(conn_str, timeout=5)
            conn.close()
        except pyodbc.Error:
            return None

        # Kết nối thành công → credentials hợp lệ
        return self._get_or_create_user(username, username, 'NhanVien')

    # ------------------------------------------------------------------
    # Tạo hoặc lấy Django User
    # ------------------------------------------------------------------
    def _get_or_create_user(self, username, ho_ten, vai_tro):
        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            user = User.objects.create_user(username=username, password=None)

        user.first_name = ho_ten
        user.is_staff = (vai_tro == 'Admin')
        user.save()
        return user

    def get_user(self, user_id):
        try:
            return User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return None
