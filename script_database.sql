--- tạo một database bất kì sau đó chạy toàn bộ script sau
CREATE TABLE dbo.DanhMuc (
    DanhMucId   int IDENTITY(1,1) PRIMARY KEY,
    TenDanhMuc  nvarchar(100) NOT NULL UNIQUE
);
GO


CREATE TABLE dbo.SanPham (
    SanPhamId   int IDENTITY(1,1) PRIMARY KEY,
    TenSanPham  nvarchar(200) NOT NULL,
    DonViTinh   nvarchar(50) NOT NULL,
    MaVach      nvarchar(50) NOT NULL UNIQUE,
    DanhMucId   int NOT NULL,
    GiaBanHienTai decimal(18,2) CHECK(GiaBanHienTai >=0), 
    TonKho      int NOT NULL DEFAULT 0 CHECK (TonKho >= 0)
);
GO


CREATE TABLE dbo.KhachHang (
    KhachHangId  int IDENTITY(1,1) PRIMARY KEY,
    TenKhachHang nvarchar(200) NOT NULL,
    SoDienThoai  nvarchar(20) NOT NULL UNIQUE,
    Email        nvarchar(320)
);
GO


CREATE TABLE dbo.KhachHangDiaChi (
    DiaChiId     int IDENTITY(1,1) PRIMARY KEY,
    KhachHangId  int NOT NULL,
    DiaChi       nvarchar(500) NOT NULL,
    LaMacDinh    bit NOT NULL DEFAULT 0
);
GO


CREATE TABLE dbo.NhanVien (
    NhanVienId  int IDENTITY(1,1) PRIMARY KEY,
    TenNhanVien nvarchar(200) NOT NULL,
    ChucVu      nvarchar(100) NOT NULL,
    DangLamViec bit NOT NULL DEFAULT 1
);
GO


CREATE TABLE dbo.NhaCungCap (
    NhaCungCapId  int IDENTITY(1,1) PRIMARY KEY,
    TenNhaCungCap nvarchar(200) NOT NULL,
    SoDienThoai   nvarchar(20),
    DiaChi        nvarchar(500)
);
GO


CREATE TABLE dbo.PhieuNhap (
    PhieuNhapId  bigint IDENTITY(1,1) PRIMARY KEY,
    NgayGioNhap  datetime2(0) NOT NULL DEFAULT SYSDATETIME(),
    NhaCungCapId int NOT NULL,
    NhanVienId   int NOT NULL
);
GO


CREATE TABLE dbo.PhieuNhapCT (
    PhieuNhapId bigint NOT NULL,
    SanPhamId   int NOT NULL,
    SoLuong     int NOT NULL CHECK (SoLuong > 0),
    DonGiaNhap  decimal(18,2) NOT NULL CHECK (DonGiaNhap >= 0),
    PRIMARY KEY (PhieuNhapId, SanPhamId)
);
GO


CREATE TABLE dbo.HoaDonBan (
    HoaDonId       bigint IDENTITY(1,1) PRIMARY KEY,
    ThoiGianTao    datetime2(0) NOT NULL DEFAULT SYSDATETIME(),
    NhanVienId     int NOT NULL,
    KhachHangId    int,
    DiaChiGiaoHang nvarchar(500),
    GiamGiaHoaDon  decimal(18,2) NOT NULL DEFAULT 0 CHECK (GiamGiaHoaDon >= 0),
    ThueSuatVAT    decimal(5,2) NOT NULL DEFAULT 0 CHECK (ThueSuatVAT BETWEEN 0 AND 100)
);
GO


CREATE TABLE dbo.HoaDonBanCT (
    HoaDonId  bigint NOT NULL,
    SanPhamId int NOT NULL,
    SoLuong   int NOT NULL CHECK (SoLuong > 0),
    DonGiaBan decimal(18,2) NOT NULL CHECK (DonGiaBan >= 0),
    PRIMARY KEY (HoaDonId, SanPhamId)
);
GO




ALTER TABLE dbo.SanPham
ADD CONSTRAINT FK_SanPham_DanhMuc
FOREIGN KEY (DanhMucId) REFERENCES dbo.DanhMuc(DanhMucId);


ALTER TABLE dbo.KhachHangDiaChi
ADD CONSTRAINT FK_KhachHangDiaChi_KhachHang
FOREIGN KEY (KhachHangId) REFERENCES dbo.KhachHang(KhachHangId);


ALTER TABLE dbo.PhieuNhap
ADD CONSTRAINT FK_PhieuNhap_NCC
FOREIGN KEY (NhaCungCapId) REFERENCES dbo.NhaCungCap(NhaCungCapId);


ALTER TABLE dbo.PhieuNhap
ADD CONSTRAINT FK_PhieuNhap_NhanVien
FOREIGN KEY (NhanVienId) REFERENCES dbo.NhanVien(NhanVienId);


ALTER TABLE dbo.PhieuNhapCT
ADD CONSTRAINT FK_PhieuNhapCT_PhieuNhap
FOREIGN KEY (PhieuNhapId) REFERENCES dbo.PhieuNhap(PhieuNhapId);


ALTER TABLE dbo.PhieuNhapCT
ADD CONSTRAINT FK_PhieuNhapCT_SanPham
FOREIGN KEY (SanPhamId) REFERENCES dbo.SanPham(SanPhamId);


ALTER TABLE dbo.HoaDonBan
ADD CONSTRAINT FK_HoaDonBan_NhanVien
FOREIGN KEY (NhanVienId) REFERENCES dbo.NhanVien(NhanVienId);


ALTER TABLE dbo.HoaDonBan
ADD CONSTRAINT FK_HoaDonBan_KhachHang
FOREIGN KEY (KhachHangId) REFERENCES dbo.KhachHang(KhachHangId);


ALTER TABLE dbo.HoaDonBanCT
ADD CONSTRAINT FK_HoaDonBanCT_HoaDon
FOREIGN KEY (HoaDonId) REFERENCES dbo.HoaDonBan(HoaDonId);


ALTER TABLE dbo.HoaDonBanCT
ADD CONSTRAINT FK_HoaDonBanCT_SanPham
FOREIGN KEY (SanPhamId) REFERENCES dbo.SanPham(SanPhamId);
GO


CREATE INDEX IX_HoaDonBan_ThoiGianTao ON dbo.HoaDonBan(ThoiGianTao);
CREATE INDEX IX_PhieuNhap_NgayGioNhap ON dbo.PhieuNhap(NgayGioNhap);
CREATE INDEX IX_HoaDonBanCT_SanPhamId ON dbo.HoaDonBanCT(SanPhamId);
CREATE INDEX IX_PhieuNhapCT_SanPhamId ON dbo.PhieuNhapCT(SanPhamId);
GO


-- =================================================================================
-- I. STORED PROCEDURES VÀ FUNCTION HỖ TRỢ
-- =================================================================================

-- 0. sp_ThemKhachHang
CREATE OR ALTER PROCEDURE sp_ThemKhachHang
    @TenKhachHang nvarchar(200),
    @SoDienThoai nvarchar(20),
    @Email nvarchar(320) = NULL,
    @KhachHangId int OUTPUT
AS
BEGIN
    SET NOCOUNT ON;
    BEGIN TRY
        IF EXISTS (SELECT 1 FROM dbo.KhachHang WHERE SoDienThoai = @SoDienThoai)
        BEGIN
            RAISERROR(N'Số điện thoại đã tồn tại.', 16, 1);
            RETURN;
        END

        INSERT INTO dbo.KhachHang (TenKhachHang, SoDienThoai, Email)
        VALUES (@TenKhachHang, @SoDienThoai, @Email);
        
        SET @KhachHangId = SCOPE_IDENTITY();
    END TRY
    BEGIN CATCH
        THROW;
    END CATCH
END
GO

-- 2. sp_TinhTongTienHoaDon
CREATE OR ALTER PROCEDURE sp_TinhTongTienHoaDon
    @HoaDonId bigint,
    @TongTien decimal(18,2) OUTPUT
AS
BEGIN
    SET NOCOUNT ON;
    DECLARE @TongHang decimal(18,2) = 0;
    DECLARE @GiamGia decimal(18,2) = 0;
    DECLARE @VAT decimal(5,2) = 0;

    SELECT @GiamGia = GiamGiaHoaDon, @VAT = ThueSuatVAT
    FROM dbo.HoaDonBan WHERE HoaDonId = @HoaDonId;

    SELECT @TongHang = ISNULL(SUM(SoLuong * DonGiaBan), 0)
    FROM dbo.HoaDonBanCT WHERE HoaDonId = @HoaDonId;

    SET @TongTien = @TongHang + (@TongHang * @VAT / 100.0) - @GiamGia;
    IF @TongTien < 0 SET @TongTien = 0;
END
GO

-- HÀM fn_TinhTongTienHoaDon (Hỗ trợ gọi trong SELECT cho SP truy vấn)
CREATE OR ALTER FUNCTION fn_TinhTongTienHoaDon (@HoaDonId bigint)
RETURNS decimal(18,2)
AS
BEGIN
    DECLARE @TongTien decimal(18,2) = 0;
    DECLARE @TongHang decimal(18,2) = 0;
    DECLARE @GiamGia decimal(18,2) = 0;
    DECLARE @VAT decimal(5,2) = 0;

    SELECT @GiamGia = GiamGiaHoaDon, @VAT = ThueSuatVAT
    FROM dbo.HoaDonBan WHERE HoaDonId = @HoaDonId;

    SELECT @TongHang = ISNULL(SUM(SoLuong * DonGiaBan), 0)
    FROM dbo.HoaDonBanCT WHERE HoaDonId = @HoaDonId;

    SET @TongTien = @TongHang + (@TongHang * @VAT / 100.0) - @GiamGia;
    IF @TongTien < 0 SET @TongTien = 0;
    
    RETURN @TongTien;
END
GO

-- 1. sp_NhapGiaoDich
CREATE OR ALTER PROCEDURE sp_NhapGiaoDich
    @TenKhachHang nvarchar(200),
    @SoDienThoai nvarchar(20),
    @Email nvarchar(320) = NULL,
    @NhanVienId int, 
    @GiamGiaHoaDon decimal(18,2) = 0,
    @ThueSuatVAT decimal(5,2) = 0,
    @DanhSachSanPhamJson nvarchar(max), -- Nhận chuỗi JSON thay vì TYPE
    @HoaDonId bigint OUTPUT
AS
BEGIN
    SET NOCOUNT ON;
    BEGIN TRANSACTION;
    BEGIN TRY
        DECLARE @KhachHangId int;

        -- Kiểm tra hoặc tạo Khách hàng
        SELECT @KhachHangId = KhachHangId FROM dbo.KhachHang WHERE SoDienThoai = @SoDienThoai;
        IF @KhachHangId IS NULL
        BEGIN
            EXEC sp_ThemKhachHang @TenKhachHang, @SoDienThoai, @Email, @KhachHangId OUTPUT;
        END

        -- Tạo Hóa Đơn
        INSERT INTO dbo.HoaDonBan (ThoiGianTao, NhanVienId, KhachHangId, GiamGiaHoaDon, ThueSuatVAT)
        VALUES (SYSDATETIME(), @NhanVienId, @KhachHangId, @GiamGiaHoaDon, @ThueSuatVAT);
        
        SET @HoaDonId = SCOPE_IDENTITY();

        -- Thêm chi tiết hóa đơn từ dữ liệu JSON
        INSERT INTO dbo.HoaDonBanCT (HoaDonId, SanPhamId, SoLuong, DonGiaBan)
        SELECT @HoaDonId, SanPhamId, SoLuong, DonGiaBan
        FROM OPENJSON(@DanhSachSanPhamJson)
        WITH (
            SanPhamId INT '$.SanPhamId',
            SoLuong INT '$.SoLuong',
            DonGiaBan DECIMAL(18,2) '$.DonGiaBan'
        );

        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        ROLLBACK TRANSACTION;
        THROW;
    END CATCH
END
GO

-- 3. sp_TaoHoaDon (Lấy thông tin và tính tổng tiền)
CREATE OR ALTER PROCEDURE sp_TaoHoaDon
    @HoaDonId bigint
AS
BEGIN
    SET NOCOUNT ON;
    
    DECLARE @TongTien decimal(18,2);
    EXEC sp_TinhTongTienHoaDon @HoaDonId, @TongTien OUTPUT;
    
    SELECT 
        h.HoaDonId, h.ThoiGianTao, 
        k.TenKhachHang, k.SoDienThoai, 
        n.TenNhanVien,
        h.GiamGiaHoaDon, h.ThueSuatVAT,
        @TongTien AS TongTienPhaiTra
    FROM dbo.HoaDonBan h
    JOIN dbo.KhachHang k ON h.KhachHangId = k.KhachHangId
    JOIN dbo.NhanVien n ON h.NhanVienId = n.NhanVienId
    WHERE h.HoaDonId = @HoaDonId;

    SELECT 
        c.SanPhamId, s.TenSanPham, c.SoLuong, c.DonGiaBan, 
        (c.SoLuong * c.DonGiaBan) AS ThanhTien
    FROM dbo.HoaDonBanCT c
    JOIN dbo.SanPham s ON c.SanPhamId = s.SanPhamId
    WHERE c.HoaDonId = @HoaDonId;
END
GO

-- 4. sp_LayLichSuMuaHangKhach
CREATE OR ALTER PROCEDURE sp_LayLichSuMuaHangKhach
    @SoDienThoai nvarchar(20)
AS
BEGIN
    SET NOCOUNT ON;
    
    SELECT 
        h.HoaDonId,
        h.ThoiGianTao,
        s.TenSanPham,
        c.SoLuong,
        c.DonGiaBan,
        -- Sử dụng UDF để tính tổng tiền (do SQL Server không cho phép dùng 'EXEC proc' trực tiếp trong SELECT)
        dbo.fn_TinhTongTienHoaDon(h.HoaDonId) AS TongTienHoaDon
    FROM dbo.HoaDonBan h
    INNER JOIN dbo.KhachHang k ON h.KhachHangId = k.KhachHangId
    INNER JOIN dbo.HoaDonBanCT c ON h.HoaDonId = c.HoaDonId
    INNER JOIN dbo.SanPham s ON c.SanPhamId = s.SanPhamId
    WHERE k.SoDienThoai = @SoDienThoai
    ORDER BY h.ThoiGianTao DESC;
END
GO

-- 5.1. sp_TruyVanGiaoDich
CREATE OR ALTER PROCEDURE sp_TruyVanGiaoDich
    @SoDienThoai nvarchar(20) = NULL,
    @HoaDonId bigint = NULL,
    @TenKhachHang nvarchar(200) = NULL,
    @MinTongTien decimal(18,2) = NULL,
    @MaxTongTien decimal(18,2) = NULL,
    @TuNgay datetime2 = NULL,
    @DenNgay datetime2 = NULL
AS
BEGIN
    SET NOCOUNT ON;
    
    SELECT 
        h.HoaDonId,
        h.ThoiGianTao,
        k.TenKhachHang,
        k.SoDienThoai,
        ISNULL(SUM(c.SoLuong * c.DonGiaBan), 0) AS TongTienHang,
        h.ThueSuatVAT,
        h.GiamGiaHoaDon,
        dbo.fn_TinhTongTienHoaDon(h.HoaDonId) AS TongThanhToan
    FROM dbo.HoaDonBan h
    INNER JOIN dbo.KhachHang k ON h.KhachHangId = k.KhachHangId
    INNER JOIN dbo.HoaDonBanCT c ON h.HoaDonId = c.HoaDonId
    WHERE (@HoaDonId IS NULL OR h.HoaDonId = @HoaDonId)
      AND (@SoDienThoai IS NULL OR k.SoDienThoai = @SoDienThoai)
      AND (@TenKhachHang IS NULL OR k.TenKhachHang LIKE N'%' + @TenKhachHang + N'%')
      AND (@TuNgay IS NULL OR h.ThoiGianTao >= @TuNgay)
      AND (@DenNgay IS NULL OR h.ThoiGianTao <= @DenNgay)
    GROUP BY 
        h.HoaDonId, h.ThoiGianTao, k.TenKhachHang, k.SoDienThoai, 
        h.ThueSuatVAT, h.GiamGiaHoaDon
    HAVING (@MinTongTien IS NULL OR dbo.fn_TinhTongTienHoaDon(h.HoaDonId) >= @MinTongTien)
       AND (@MaxTongTien IS NULL OR dbo.fn_TinhTongTienHoaDon(h.HoaDonId) <= @MaxTongTien)
    ORDER BY h.ThoiGianTao DESC;
END
GO

-- 6. sp_ThongKeBanHang
CREATE OR ALTER PROCEDURE sp_ThongKeBanHang
    @TuNgay datetime2,
    @DenNgay datetime2,
    @KieuThongKe varchar(20) -- 'SOLUONG' hoặc 'GIATIEN'
AS
BEGIN
    SET NOCOUNT ON;
    
    IF @KieuThongKe = 'SOLUONG'
    BEGIN
        SELECT 
            c.SanPhamId,
            s.TenSanPham,
            SUM(c.SoLuong) AS TongSoLuong
        FROM dbo.HoaDonBan h
        JOIN dbo.HoaDonBanCT c ON h.HoaDonId = c.HoaDonId
        JOIN dbo.SanPham s ON c.SanPhamId = s.SanPhamId
        WHERE h.ThoiGianTao >= @TuNgay AND h.ThoiGianTao <= @DenNgay
        GROUP BY c.SanPhamId, s.TenSanPham
        ORDER BY TongSoLuong DESC;
    END
    ELSE IF @KieuThongKe = 'GIATIEN'
    BEGIN
        SELECT 
            c.SanPhamId,
            s.TenSanPham,
            SUM(c.SoLuong * c.DonGiaBan) AS TongDoanhThu
        FROM dbo.HoaDonBan h
        JOIN dbo.HoaDonBanCT c ON h.HoaDonId = c.HoaDonId
        JOIN dbo.SanPham s ON c.SanPhamId = s.SanPhamId
        WHERE h.ThoiGianTao >= @TuNgay AND h.ThoiGianTao <= @DenNgay
        GROUP BY c.SanPhamId, s.TenSanPham
        ORDER BY TongDoanhThu DESC;
    END
END
GO

-- 7. sp_SuaChiTietGiaoDich
CREATE OR ALTER PROCEDURE sp_SuaChiTietGiaoDich
    @HoaDonId bigint,
    @DanhSachSanPhamJson nvarchar(max) -- Nhận chuỗi JSON thay vì TYPE
AS
BEGIN
    SET NOCOUNT ON;
    BEGIN TRANSACTION;
    BEGIN TRY
        -- Trả lại tồn kho của các sản phẩm cũ trước khi xóa (Vì trigger xóa không cover điều này)
        UPDATE s
        SET s.TonKho = s.TonKho + c.SoLuong
        FROM dbo.SanPham s
        JOIN dbo.HoaDonBanCT c ON s.SanPhamId = c.SanPhamId
        WHERE c.HoaDonId = @HoaDonId;

        -- Xóa toàn bộ chi tiết cũ
        DELETE FROM dbo.HoaDonBanCT WHERE HoaDonId = @HoaDonId;

        -- Thêm lại chi tiết mới từ dữ liệu JSON (trigger AFTER INSERT sẽ tự động trừ lại tồn kho)
        INSERT INTO dbo.HoaDonBanCT (HoaDonId, SanPhamId, SoLuong, DonGiaBan)
        SELECT @HoaDonId, SanPhamId, SoLuong, DonGiaBan
        FROM OPENJSON(@DanhSachSanPhamJson)
        WITH (
            SanPhamId INT '$.SanPhamId',
            SoLuong INT '$.SoLuong',
            DonGiaBan DECIMAL(18,2) '$.DonGiaBan'
        );

        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        ROLLBACK TRANSACTION;
        THROW;
    END CATCH
END
GO

-- =================================================================================
-- II. TRIGGERS (6 Triggers)
-- =================================================================================

-- 1. Trg_KhongChoBanKhiTonKhoKhongDu
CREATE OR ALTER TRIGGER Trg_KhongChoBanKhiTonKhoKhongDu
ON dbo.HoaDonBanCT
FOR INSERT, UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    
    IF EXISTS (
        SELECT 1
        FROM inserted i
        INNER JOIN dbo.SanPham sp ON i.SanPhamId = sp.SanPhamId
        WHERE sp.TonKho < i.SoLuong
    )
    BEGIN
        RAISERROR(N'Tồn kho không đủ để đáp ứng số lượng bán.', 16, 1);
        ROLLBACK TRANSACTION;
    END
END
GO

-- 2. Trg_TangTonKhoKhiNhap
CREATE OR ALTER TRIGGER Trg_TangTonKhoKhiNhap
ON dbo.PhieuNhapCT
AFTER INSERT
AS
BEGIN
    SET NOCOUNT ON;
    
    UPDATE sp
    SET sp.TonKho = sp.TonKho + i.SoLuong
    FROM dbo.SanPham sp
    INNER JOIN inserted i ON sp.SanPhamId = i.SanPhamId;
END
GO

-- 3. Trg_GiamTonKhoKhiBan
CREATE OR ALTER TRIGGER Trg_GiamTonKhoKhiBan
ON dbo.HoaDonBanCT
AFTER INSERT
AS
BEGIN
    SET NOCOUNT ON;
    
    UPDATE sp
    SET sp.TonKho = sp.TonKho - i.SoLuong
    FROM dbo.SanPham sp
    INNER JOIN inserted i ON sp.SanPhamId = i.SanPhamId;
END
GO

-- 4. Trg_CanhBaoTonKhoThap
CREATE OR ALTER TRIGGER Trg_CanhBaoTonKhoThap
ON dbo.SanPham
AFTER UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    
    IF UPDATE(TonKho)
    BEGIN
        IF EXISTS (SELECT 1 FROM inserted WHERE TonKho < 10 AND TonKho >= 0)
        BEGIN
            PRINT N'CẢNH BÁO: Tồn kho của một số sản phẩm đang ở mức thấp (dưới 10). Vui lòng nhập thêm hàng!';
        END
    END
END
GO

-- 5. Trg_MotDiaChiMacDinh
CREATE OR ALTER TRIGGER Trg_MotDiaChiMacDinh
ON dbo.KhachHangDiaChi
AFTER INSERT, UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    
    IF EXISTS (SELECT 1 FROM inserted WHERE LaMacDinh = 1)
    BEGIN
        UPDATE khdc
        SET LaMacDinh = 0
        FROM dbo.KhachHangDiaChi khdc
        INNER JOIN inserted i ON khdc.KhachHangId = i.KhachHangId
        WHERE khdc.DiaChiId <> i.DiaChiId
          AND khdc.LaMacDinh = 1;
    END
END
GO

-- 6. Trg_KhongXoaNhanVienDangLamViec
CREATE OR ALTER TRIGGER Trg_KhongXoaNhanVienDangLamViec
ON dbo.NhanVien
FOR DELETE
AS
BEGIN
    SET NOCOUNT ON;
    
    IF EXISTS (SELECT 1 FROM deleted WHERE DangLamViec = 1)
    BEGIN
        RAISERROR(N'Không thể xóa dữ liệu nhân viên đang làm việc do bảo toàn nghiệp vụ.', 16, 1);
        ROLLBACK TRANSACTION;
    END
END
GO
-- =================================================================================
-- I. STORED PROCEDURES VÀ FUNCTION HỖ TRỢ
-- =================================================================================

-- 0. sp_ThemKhachHang
CREATE OR ALTER PROCEDURE sp_ThemKhachHang
    @TenKhachHang nvarchar(200),
    @SoDienThoai nvarchar(20),
    @Email nvarchar(320) = NULL,
    @KhachHangId int OUTPUT
AS
BEGIN
    SET NOCOUNT ON;
    BEGIN TRY
        IF EXISTS (SELECT 1 FROM dbo.KhachHang WHERE SoDienThoai = @SoDienThoai)
        BEGIN
            RAISERROR(N'Số điện thoại đã tồn tại.', 16, 1);
            RETURN;
        END

        INSERT INTO dbo.KhachHang (TenKhachHang, SoDienThoai, Email)
        VALUES (@TenKhachHang, @SoDienThoai, @Email);
        
        SET @KhachHangId = SCOPE_IDENTITY();
    END TRY
    BEGIN CATCH
        THROW;
    END CATCH
END
GO

-- 2. sp_TinhTongTienHoaDon
CREATE OR ALTER PROCEDURE sp_TinhTongTienHoaDon
    @HoaDonId bigint,
    @TongTien decimal(18,2) OUTPUT
AS
BEGIN
    SET NOCOUNT ON;
    DECLARE @TongHang decimal(18,2) = 0;
    DECLARE @GiamGia decimal(18,2) = 0;
    DECLARE @VAT decimal(5,2) = 0;

    SELECT @GiamGia = GiamGiaHoaDon, @VAT = ThueSuatVAT
    FROM dbo.HoaDonBan WHERE HoaDonId = @HoaDonId;

    SELECT @TongHang = ISNULL(SUM(SoLuong * DonGiaBan), 0)
    FROM dbo.HoaDonBanCT WHERE HoaDonId = @HoaDonId;

    SET @TongTien = @TongHang + (@TongHang * @VAT / 100.0) - @GiamGia;
    IF @TongTien < 0 SET @TongTien = 0;
END
GO

-- HÀM fn_TinhTongTienHoaDon (Hỗ trợ gọi trong SELECT cho SP truy vấn)
CREATE OR ALTER FUNCTION fn_TinhTongTienHoaDon (@HoaDonId bigint)
RETURNS decimal(18,2)
AS
BEGIN
    DECLARE @TongTien decimal(18,2) = 0;
    DECLARE @TongHang decimal(18,2) = 0;
    DECLARE @GiamGia decimal(18,2) = 0;
    DECLARE @VAT decimal(5,2) = 0;

    SELECT @GiamGia = GiamGiaHoaDon, @VAT = ThueSuatVAT
    FROM dbo.HoaDonBan WHERE HoaDonId = @HoaDonId;

    SELECT @TongHang = ISNULL(SUM(SoLuong * DonGiaBan), 0)
    FROM dbo.HoaDonBanCT WHERE HoaDonId = @HoaDonId;

    SET @TongTien = @TongHang + (@TongHang * @VAT / 100.0) - @GiamGia;
    IF @TongTien < 0 SET @TongTien = 0;
    
    RETURN @TongTien;
END
GO