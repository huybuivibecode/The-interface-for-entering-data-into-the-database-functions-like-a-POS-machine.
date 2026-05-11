# This is an auto-generated Django model module.
# You'll have to do the following manually to clean this up:
#   * Rearrange models' order
#   * Make sure each model has one field with primary_key=True
#   * Make sure each ForeignKey and OneToOneField has `on_delete` set to the desired behavior
#   * Remove `managed = False` lines if you wish to allow Django to create, modify, and delete the table
# Feel free to rename the models, but don't rename db_table values or field names.
from django.db import models


class Danhmuc(models.Model):
    danhmucid = models.AutoField(db_column='DanhMucId', primary_key=True)  # Field name made lowercase.
    tendanhmuc = models.CharField(db_column='TenDanhMuc', unique=True, max_length=100, db_collation='SQL_Latin1_General_CP1_CI_AS')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'DanhMuc'


class Hoadonban(models.Model):
    hoadonid = models.BigAutoField(db_column='HoaDonId', primary_key=True)  # Field name made lowercase.
    thoigiantao = models.DateTimeField(db_column='ThoiGianTao')  # Field name made lowercase.
    nhanvienid = models.ForeignKey('Nhanvien', models.DO_NOTHING, db_column='NhanVienId')  # Field name made lowercase.
    khachhangid = models.ForeignKey('Khachhang', models.DO_NOTHING, db_column='KhachHangId', blank=True, null=True)  # Field name made lowercase.
    diachigiaohang = models.CharField(db_column='DiaChiGiaoHang', max_length=500, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    giamgiahoadon = models.DecimalField(db_column='GiamGiaHoaDon', max_digits=18, decimal_places=2)  # Field name made lowercase.
    thuesuatvat = models.DecimalField(db_column='ThueSuatVAT', max_digits=5, decimal_places=2)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'HoaDonBan'


class Hoadonbanct(models.Model):
    pk = models.CompositePrimaryKey('hoadonid', 'sanphamid')
    hoadonid = models.ForeignKey(Hoadonban, models.DO_NOTHING, db_column='HoaDonId')  # Field name made lowercase.
    sanphamid = models.ForeignKey('Sanpham', models.DO_NOTHING, db_column='SanPhamId')  # Field name made lowercase.
    soluong = models.IntegerField(db_column='SoLuong')  # Field name made lowercase.
    dongiaban = models.DecimalField(db_column='DonGiaBan', max_digits=18, decimal_places=2)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'HoaDonBanCT'


class Khachhang(models.Model):
    khachhangid = models.AutoField(db_column='KhachHangId', primary_key=True)  # Field name made lowercase.
    tenkhachhang = models.CharField(db_column='TenKhachHang', max_length=200, db_collation='SQL_Latin1_General_CP1_CI_AS')  # Field name made lowercase.
    sodienthoai = models.CharField(db_column='SoDienThoai', unique=True, max_length=20, db_collation='SQL_Latin1_General_CP1_CI_AS')  # Field name made lowercase.
    email = models.CharField(db_column='Email', max_length=320, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'KhachHang'


class Khachhangdiachi(models.Model):
    diachiid = models.AutoField(db_column='DiaChiId', primary_key=True)  # Field name made lowercase.
    khachhangid = models.ForeignKey(Khachhang, models.DO_NOTHING, db_column='KhachHangId')  # Field name made lowercase.
    diachi = models.CharField(db_column='DiaChi', max_length=500, db_collation='SQL_Latin1_General_CP1_CI_AS')  # Field name made lowercase.
    lamacdinh = models.BooleanField(db_column='LaMacDinh')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'KhachHangDiaChi'


class Nhacungcap(models.Model):
    nhacungcapid = models.AutoField(db_column='NhaCungCapId', primary_key=True)  # Field name made lowercase.
    tennhacungcap = models.CharField(db_column='TenNhaCungCap', max_length=200, db_collation='SQL_Latin1_General_CP1_CI_AS')  # Field name made lowercase.
    sodienthoai = models.CharField(db_column='SoDienThoai', max_length=20, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    diachi = models.CharField(db_column='DiaChi', max_length=500, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'NhaCungCap'


class Nhanvien(models.Model):
    nhanvienid = models.AutoField(db_column='NhanVienId', primary_key=True)  # Field name made lowercase.
    tennhanvien = models.CharField(db_column='TenNhanVien', max_length=200, db_collation='SQL_Latin1_General_CP1_CI_AS')  # Field name made lowercase.
    chucvu = models.CharField(db_column='ChucVu', max_length=100, db_collation='SQL_Latin1_General_CP1_CI_AS')  # Field name made lowercase.
    danglamviec = models.BooleanField(db_column='DangLamViec')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'NhanVien'


class Phieunhap(models.Model):
    phieunhapid = models.BigAutoField(db_column='PhieuNhapId', primary_key=True)  # Field name made lowercase.
    ngaygionhap = models.DateTimeField(db_column='NgayGioNhap')  # Field name made lowercase.
    nhacungcapid = models.ForeignKey(Nhacungcap, models.DO_NOTHING, db_column='NhaCungCapId')  # Field name made lowercase.
    nhanvienid = models.ForeignKey(Nhanvien, models.DO_NOTHING, db_column='NhanVienId')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'PhieuNhap'


class Phieunhapct(models.Model):
    pk = models.CompositePrimaryKey('phieunhapid', 'sanphamid')
    phieunhapid = models.ForeignKey(Phieunhap, models.DO_NOTHING, db_column='PhieuNhapId')  # Field name made lowercase.
    sanphamid = models.ForeignKey('Sanpham', models.DO_NOTHING, db_column='SanPhamId')  # Field name made lowercase.
    soluong = models.IntegerField(db_column='SoLuong')  # Field name made lowercase.
    dongianhap = models.DecimalField(db_column='DonGiaNhap', max_digits=18, decimal_places=2)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'PhieuNhapCT'


class Sanpham(models.Model):
    sanphamid = models.AutoField(db_column='SanPhamId', primary_key=True)  # Field name made lowercase.
    tensanpham = models.CharField(db_column='TenSanPham', max_length=200, db_collation='SQL_Latin1_General_CP1_CI_AS')  # Field name made lowercase.
    donvitinh = models.CharField(db_column='DonViTinh', max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS')  # Field name made lowercase.
    mavach = models.CharField(db_column='MaVach', unique=True, max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS')  # Field name made lowercase.
    danhmucid = models.ForeignKey(Danhmuc, models.DO_NOTHING, db_column='DanhMucId')  # Field name made lowercase.
    tonkho = models.IntegerField(db_column='TonKho')  # Field name made lowercase.
    giabanhientai = models.DecimalField(db_column='GiaBanHienTai', max_digits=18, decimal_places=2, blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'SanPham'


class AuthGroup(models.Model):
    name = models.CharField(unique=True, max_length=150, db_collation='SQL_Latin1_General_CP1_CI_AS')

    class Meta:
        managed = False
        db_table = 'auth_group'


class AuthGroupPermissions(models.Model):
    id = models.BigAutoField(primary_key=True)
    group = models.ForeignKey(AuthGroup, models.DO_NOTHING)
    permission = models.ForeignKey('AuthPermission', models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'auth_group_permissions'
        unique_together = (('group', 'permission'),)


class AuthPermission(models.Model):
    name = models.CharField(max_length=255, db_collation='SQL_Latin1_General_CP1_CI_AS')
    content_type = models.ForeignKey('DjangoContentType', models.DO_NOTHING)
    codename = models.CharField(max_length=100, db_collation='SQL_Latin1_General_CP1_CI_AS')

    class Meta:
        managed = False
        db_table = 'auth_permission'
        unique_together = (('content_type', 'codename'),)


class AuthUser(models.Model):
    password = models.CharField(max_length=128, db_collation='SQL_Latin1_General_CP1_CI_AS')
    last_login = models.DateTimeField(blank=True, null=True)
    is_superuser = models.BooleanField()
    username = models.CharField(unique=True, max_length=150, db_collation='SQL_Latin1_General_CP1_CI_AS')
    first_name = models.CharField(max_length=150, db_collation='SQL_Latin1_General_CP1_CI_AS')
    last_name = models.CharField(max_length=150, db_collation='SQL_Latin1_General_CP1_CI_AS')
    email = models.CharField(max_length=254, db_collation='SQL_Latin1_General_CP1_CI_AS')
    is_staff = models.BooleanField()
    is_active = models.BooleanField()
    date_joined = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'auth_user'


class AuthUserGroups(models.Model):
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(AuthUser, models.DO_NOTHING)
    group = models.ForeignKey(AuthGroup, models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'auth_user_groups'
        unique_together = (('user', 'group'),)


class AuthUserUserPermissions(models.Model):
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(AuthUser, models.DO_NOTHING)
    permission = models.ForeignKey(AuthPermission, models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'auth_user_user_permissions'
        unique_together = (('user', 'permission'),)


class DjangoAdminLog(models.Model):
    action_time = models.DateTimeField()
    object_id = models.TextField(db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    object_repr = models.CharField(max_length=200, db_collation='SQL_Latin1_General_CP1_CI_AS')
    action_flag = models.SmallIntegerField()
    change_message = models.TextField(db_collation='SQL_Latin1_General_CP1_CI_AS')
    content_type = models.ForeignKey('DjangoContentType', models.DO_NOTHING, blank=True, null=True)
    user = models.ForeignKey(AuthUser, models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'django_admin_log'


class DjangoContentType(models.Model):
    app_label = models.CharField(max_length=100, db_collation='SQL_Latin1_General_CP1_CI_AS')
    model = models.CharField(max_length=100, db_collation='SQL_Latin1_General_CP1_CI_AS')

    class Meta:
        managed = False
        db_table = 'django_content_type'
        unique_together = (('app_label', 'model'),)


class DjangoMigrations(models.Model):
    id = models.BigAutoField(primary_key=True)
    app = models.CharField(max_length=255, db_collation='SQL_Latin1_General_CP1_CI_AS')
    name = models.CharField(max_length=255, db_collation='SQL_Latin1_General_CP1_CI_AS')
    applied = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'django_migrations'


class DjangoSession(models.Model):
    session_key = models.CharField(primary_key=True, max_length=40, db_collation='SQL_Latin1_General_CP1_CI_AS')
    session_data = models.TextField(db_collation='SQL_Latin1_General_CP1_CI_AS')
    expire_date = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'django_session'
