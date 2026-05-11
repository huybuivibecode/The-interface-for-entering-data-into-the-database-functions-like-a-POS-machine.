from django.urls import path
from . import views

urlpatterns = [
    # Đăng nhập / Đăng xuất
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Trang chủ
    path('', views.trang_chu, name='trang_chu'),
    
    # API AJAX (Javascript fetch, không reload trang)
    path('api/tim-sanpham/', views.api_tim_sanpham, name='api_tim_sanpham'),
    path('api/tim-khachhang/', views.api_tim_khachhang, name='api_tim_khachhang'),
    path('api/them-khachhang/', views.api_them_khachhang, name='api_them_khachhang'),
    
    # Các trang chính
    path('pos/', views.pos_view, name='pos_view'),
    path('hoa-don/<int:hoadon_id>/', views.hoa_don_view, name='hoa_don_view'),
    path('xuat-hoa-don/', views.xuat_hoa_don_view, name='xuat_hoa_don_view'),
    path('lich-su/', views.lich_su_view, name='lich_su_view'),
    path('truy-van/', views.truy_van_view, name='truy_van_view'),
    path('thong-ke/', views.thong_ke_view, name='thong_ke_view'),
]
