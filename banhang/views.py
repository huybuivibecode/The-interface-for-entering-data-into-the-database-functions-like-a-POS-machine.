import json
from decimal import Decimal
from datetime import datetime

from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.db import connection
from django.views.decorators.http import require_GET, require_POST
from django.views.decorators.csrf import csrf_protect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout

from .models import Sanpham, Nhanvien, Khachhang


# ============================================================
# ĐĂNG NHẬP / ĐĂNG XUẤT
# ============================================================

def login_view(request):
    """Trang đăng nhập cho nhân viên."""
    error = ''
    if request.method == 'POST':
        username = request.POST.get('username', '')
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('trang_chu')
        else:
            error = 'Sai tên đăng nhập hoặc mật khẩu!'
    return render(request, 'banhang/login.html', {'error': error})


def logout_view(request):
    logout(request)
    return redirect('trang_chu')


# ============================================================
# TRANG CHỦ (Landing page – ai cũng xem được, nhưng chức năng cần đăng nhập)
# ============================================================

def trang_chu(request):
    sanphams = Sanpham.objects.all()
    return render(request, 'banhang/index.html', {'sanphams': sanphams})


# ============================================================
# API AJAX (Fetch không load lại trang)
# ============================================================

@login_required(login_url='/login/')
@require_GET
def api_tim_sanpham(request):
    """Tìm sản phẩm theo tên hoặc mã vạch - Trả JSON cho Javascript fetch()."""
    q = request.GET.get('q', '').strip()
    if len(q) < 1:
        return JsonResponse({'results': []})
    
    sanphams = Sanpham.objects.filter(tensanpham__icontains=q)[:20]
    data = [{
        'SanPhamId': sp.sanphamid,
        'TenSanPham': sp.tensanpham,
        'DonViTinh': sp.donvitinh,
        'MaVach': sp.mavach,
        'TonKho': sp.tonkho,
        'GiaBan': float(sp.giabanhientai) if sp.giabanhientai else 0,
    } for sp in sanphams]
    return JsonResponse({'results': data})


@login_required(login_url='/login/')
@require_GET
def api_tim_khachhang(request):
    """Tìm khách hàng theo SĐT - Trả JSON cho Javascript fetch()."""
    sdt = request.GET.get('sdt', '').strip()
    if len(sdt) < 3:
        return JsonResponse({'found': False})
    
    try:
        kh = Khachhang.objects.get(sodienthoai=sdt)
        return JsonResponse({
            'found': True,
            'KhachHangId': kh.khachhangid,
            'TenKhachHang': kh.tenkhachhang,
            'SoDienThoai': kh.sodienthoai,
            'Email': kh.email or '',
        })
    except Khachhang.DoesNotExist:
        return JsonResponse({'found': False})


@login_required(login_url='/login/')
@require_POST
@csrf_protect
def api_them_khachhang(request):
    """Thêm khách hàng mới — Trả JSON cho Javascript fetch()."""
    ten = request.POST.get('TenKhachHang', '').strip()
    sdt = request.POST.get('SoDienThoai', '').strip()
    email = request.POST.get('Email', '').strip() or None
    dia_chi = request.POST.get('DiaChi', '').strip()

    if not ten or not sdt:
        return JsonResponse({'ok': False, 'error': 'Tên và SĐT không được để trống.'})

    # Kiểm tra trùng SĐT
    if Khachhang.objects.filter(sodienthoai=sdt).exists():
        kh = Khachhang.objects.get(sodienthoai=sdt)
        return JsonResponse({
            'ok': True, 'existed': True,
            'KhachHangId': kh.khachhangid,
            'TenKhachHang': kh.tenkhachhang,
            'SoDienThoai': kh.sodienthoai,
        })

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO dbo.KhachHang (TenKhachHang, SoDienThoai, Email) VALUES (%s, %s, %s)",
                [ten, sdt, email]
            )
            cursor.execute("SELECT SCOPE_IDENTITY()")
            new_id = int(cursor.fetchone()[0])

            # Nếu có địa chỉ → lưu vào KhachHangDiaChi (mặc định)
            if dia_chi:
                cursor.execute(
                    "INSERT INTO dbo.KhachHangDiaChi (KhachHangId, DiaChi, LaMacDinh) VALUES (%s, %s, 1)",
                    [new_id, dia_chi]
                )

        return JsonResponse({
            'ok': True, 'existed': False,
            'KhachHangId': new_id,
            'TenKhachHang': ten,
            'SoDienThoai': sdt,
        })
    except Exception as e:
        return JsonResponse({'ok': False, 'error': str(e)})


# ============================================================
# BÁN HÀNG (POS) – Gọi sp_NhapGiaoDich
# ============================================================

@login_required(login_url='/login/')
def pos_view(request):
    if request.method == 'POST':
        khachhang_id = request.POST.get('KhachHangId')
        nhanvien_id = request.POST.get('NhanVienId')
        
        giam_gia = request.POST.get('GiamGiaHoaDon')
        giam_gia = float(giam_gia) if giam_gia else 0
        
        vat = request.POST.get('ThueSuatVAT')
        vat = float(vat) if vat else 0
        
        # Nhận danh sách sản phẩm từ giỏ hàng (JSON)
        cart_json = request.POST.get('CartJson', '[]')
        try:
            cart = json.loads(cart_json)
        except json.JSONDecodeError:
            cart = []
        
        if not cart:
            sanphams = Sanpham.objects.all()
            nhanviens = Nhanvien.objects.filter(danglamviec=True)
            khachhangs = Khachhang.objects.all()
            return render(request, 'banhang/pos.html', {
                'sanphams': sanphams, 'nhanviens': nhanviens, 'khachhangs': khachhangs,
                'error': 'Giỏ hàng trống!',
            })
        
        try:
            with connection.cursor() as cursor:
                # 1) Tạo hóa đơn → sp_NhapGiaoDich (chỉ header)
                cursor.execute("""
                    DECLARE @HoaDonId bigint;
                    EXEC sp_NhapGiaoDich 
                        @KhachHangId=%s, @NhanVienId=%s, 
                        @GiamGiaHoaDon=%s, @ThueSuatVAT=%s, 
                        @HoaDonId=@HoaDonId OUTPUT;
                    SELECT @HoaDonId;
                """, [khachhang_id, nhanvien_id, giam_gia, vat])
                row = cursor.fetchone()
                hoadon_id = row[0] if row else None
                
                # 2) Thêm từng SP → sp_NhapGiaoDichChiTiet
                for item in cart:
                    cursor.execute("""
                        EXEC sp_NhapGiaoDichChiTiet 
                            @HoaDonId=%s, @SanPhamId=%s, @SoLuong=%s, @DonGiaBan=%s
                    """, [hoadon_id, item['SanPhamId'], item['SoLuong'], item['DonGiaBan']]
                    )
            
            return redirect(f'/hoa-don/{hoadon_id}/')
        except Exception as e:
            sanphams = Sanpham.objects.all()
            nhanviens = Nhanvien.objects.filter(danglamviec=True)
            khachhangs = Khachhang.objects.all()
            return render(request, 'banhang/pos.html', {
                'sanphams': sanphams, 'nhanviens': nhanviens, 'khachhangs': khachhangs,
                'error': str(e),
            })
        
    sanphams = Sanpham.objects.all()
    nhanviens = Nhanvien.objects.filter(danglamviec=True)
    khachhangs = Khachhang.objects.all()
    return render(request, 'banhang/pos.html', {
        'sanphams': sanphams, 'nhanviens': nhanviens, 'khachhangs': khachhangs,
    })


# ============================================================
# CHI TIẾT HÓA ĐƠN – Gọi sp_TaoHoaDon
# ============================================================

@login_required(login_url='/login/')
def hoa_don_view(request, hoadon_id):
    """Xem chi tiết 1 Hóa đơn – gọi sp_TaoHoaDon."""
    header = {}
    details = []
    dia_chi = ''
    try:
        with connection.cursor() as cursor:
            cursor.execute("EXEC sp_TaoHoaDon @HoaDonId=%s", [hoadon_id])
            cols1 = [col[0] for col in cursor.description]
            row = cursor.fetchone()
            if row:
                header = dict(zip(cols1, row))
            
            if cursor.nextset():
                cols2 = [col[0] for col in cursor.description]
                details = [dict(zip(cols2, r)) for r in cursor.fetchall()]
        
        # sp_TaoHoaDon không trả DiaChiGiaoHang → query riêng
        with connection.cursor() as cursor:
            cursor.execute("SELECT DiaChiGiaoHang FROM dbo.HoaDonBan WHERE HoaDonId=%s", [hoadon_id])
            r = cursor.fetchone()
            dia_chi = r[0] if r and r[0] else ''
    except Exception:
        pass
    
    return render(request, 'banhang/hoa_don.html', {
        'header': header, 'details': details, 'hoadon_id': hoadon_id, 'dia_chi': dia_chi,
    })


# ============================================================
# TRUY XUẤT & TẠO HÓA ĐƠN – Gọi sp_TaoHoaDon
# ============================================================

@login_required(login_url='/login/')
def xuat_hoa_don_view(request):
    """Truy xuất hóa đơn: tìm theo SĐT (danh sách) hoặc mã HĐ (chi tiết)."""
    sdt = request.GET.get('SoDienThoai', '').strip()
    hoadon_id = request.GET.get('HoaDonId', '').strip()
    
    header = {}
    details = []
    invoices = []  # Danh sách HĐ khi tìm theo SĐT
    error = ''
    
    # Nếu có mã HĐ → gọi sp_TaoHoaDon (xem chi tiết)
    if hoadon_id:
        try:
            hoadon_id = int(hoadon_id)
            with connection.cursor() as cursor:
                cursor.execute("EXEC sp_TaoHoaDon @HoaDonId=%s", [hoadon_id])
                if cursor.description:
                    cols1 = [col[0] for col in cursor.description]
                    row = cursor.fetchone()
                    if row:
                        header = dict(zip(cols1, row))
                    else:
                        error = f'Không tìm thấy hóa đơn #{hoadon_id}'
                    if cursor.nextset() and cursor.description:
                        cols2 = [col[0] for col in cursor.description]
                        details = [dict(zip(cols2, r)) for r in cursor.fetchall()]
                else:
                    error = f'Không tìm thấy hóa đơn #{hoadon_id}'
        except ValueError:
            error = 'Mã hóa đơn phải là số!'
        except Exception as e:
            error = str(e)
    
    # Nếu có SĐT → tìm danh sách hóa đơn của KH đó
    elif sdt:
        try:
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT h.HoaDonId, h.ThoiGianTao, k.TenKhachHang, k.SoDienThoai,
                           n.TenNhanVien, h.GiamGiaHoaDon, h.ThueSuatVAT,
                           dbo.fn_TinhTongTienHoaDon(h.HoaDonId) AS TongTien
                    FROM dbo.HoaDonBan h
                    INNER JOIN dbo.KhachHang k ON h.KhachHangId = k.KhachHangId
                    INNER JOIN dbo.NhanVien n ON h.NhanVienId = n.NhanVienId
                    WHERE k.SoDienThoai = %s
                    ORDER BY h.ThoiGianTao DESC
                """, [sdt])
                if cursor.description:
                    cols = [col[0] for col in cursor.description]
                    invoices = [dict(zip(cols, r)) for r in cursor.fetchall()]
                if not invoices:
                    error = f'Không tìm thấy hóa đơn cho SĐT: {sdt}'
        except Exception as e:
            error = str(e)
    
    return render(request, 'banhang/xuat_hoa_don.html', {
        'header': header, 'details': details, 'invoices': invoices,
        'hoadon_id': hoadon_id, 'sdt': sdt, 'error': error,
    })
# ============================================================
# LỊCH SỬ MUA HÀNG – Gọi sp_LayLichSuMuaHangKhach
# ============================================================

@login_required(login_url='/login/')
def lich_su_view(request):
    sdt = request.GET.get('sdt', '')
    results = []
    if sdt:
        try:
            with connection.cursor() as cursor:
                cursor.execute("EXEC sp_LayLichSuMuaHangKhach @SoDienThoai=%s", [sdt])
                columns = [col[0] for col in cursor.description]
                results = [dict(zip(columns, row)) for row in cursor.fetchall()]
        except Exception:
            pass
    return render(request, 'banhang/lich_su.html', {'results': results, 'sdt': sdt})


# ============================================================
# TRUY VẤN GIAO DỊCH – Gọi sp_TruyVanGiaoDich
# ============================================================

@login_required(login_url='/login/')
def truy_van_view(request):
    results = []
    sdt = request.GET.get('SoDienThoai', '').strip() or None
    ten_kh = request.GET.get('TenKhachHang', '').strip() or None
    hoadon_id = request.GET.get('HoaDonId', '').strip() or None
    tu_ngay = request.GET.get('TuNgay', '').strip() or None
    den_ngay = request.GET.get('DenNgay', '').strip() or None
    
    if any([sdt, ten_kh, hoadon_id, tu_ngay, den_ngay]):
        try:
            with connection.cursor() as cursor:
                cursor.execute("""
                    EXEC sp_TruyVanGiaoDich 
                        @SoDienThoai=%s, @HoaDonId=%s, @TenKhachHang=%s, 
                        @MinTongTien=NULL, @MaxTongTien=NULL, @TuNgay=%s, @DenNgay=%s
                """, [sdt, hoadon_id, ten_kh, tu_ngay, den_ngay])
                columns = [col[0] for col in cursor.description]
                results = [dict(zip(columns, row)) for row in cursor.fetchall()]
        except Exception:
            pass
            
    return render(request, 'banhang/truy_van.html', {'results': results})


# ============================================================
# THỐNG KÊ BÁN HÀNG – Gọi sp_ThongKeBanHang
# ============================================================

@login_required(login_url='/login/')
def thong_ke_view(request):
    results = []
    kieu = request.GET.get('kieu', 'SOLUONG')
    tu_ngay = request.GET.get('TuNgay', '')
    den_ngay = request.GET.get('DenNgay', '')
    
    if tu_ngay and den_ngay:
        try:
            with connection.cursor() as cursor:
                cursor.execute("""
                    EXEC sp_ThongKeBanHang @TuNgay=%s, @DenNgay=%s, @KieuThongKe=%s
                """, [tu_ngay, den_ngay, kieu])
                columns = [col[0] for col in cursor.description]
                results = [dict(zip(columns, row)) for row in cursor.fetchall()]
        except Exception:
            pass
            
    return render(request, 'banhang/thong_ke.html', {
        'results': results, 'kieu': kieu, 'tu_ngay': tu_ngay, 'den_ngay': den_ngay,
    })
