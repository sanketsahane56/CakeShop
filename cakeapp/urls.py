from django.urls import path
from cakeapp import views

urlpatterns = [
    path('', views.homepage, name='index'),
    path('index/', views.homepage, name='homepage_alt'),
    path('product/', views.product_catalog, name='product'),
    path('product/<int:cake_id>/', views.product_detail, name='product_detail'),
    path('api/quickview/<int:cake_id>/', views.quick_view_api, name='quick_view_api'),
    path('mothers/', views.mothers_special, name='mothers'),
    path('cake-builder/', views.cake_builder_view, name='cake_builder'),
    
    # Cart routes
    path('cart/', views.cart_view, name='cart'),
    path('cart/add/', views.add_to_cart, name='add_to_cart'),
    path('cart/update/', views.update_cart, name='update_cart'),
    path('cart/clear/', views.clear_cart, name='clear_cart'),
    
    # Checkout routes
    path('payment/', views.checkout_view, name='payment_now'),
    path('payment_now/', views.checkout_view, name='payment_now_alt'),
    path('order-success/<str:order_id>/', views.order_success_view, name='order_success'),
    
    # Pages
    path('about/', views.about_view, name='about'),
    path('contact/', views.contact_view, name='contact'),
    path('review/', views.review_view, name='review'),
    
    # User Auth & Forgot Password
    path('login/', views.login_view, name='login'),
    path('registration/', views.registration_view, name='registration'),
    path('signup/', views.registration_view, name='signup_alt'),
    path('logout/', views.logout_view, name='logout'),
    path('LogOut/', views.logout_view, name='logout_alt'),
    path('profile/', views.profile_view, name='profile'),
    path('forgot-password/', views.forgot_password_view, name='forgot_password'),
    path('verify-otp/', views.verify_otp_view, name='verify_otp'),

    # Admin Panel Dashboard routes
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-dashboard/cake/add/', views.admin_add_cake, name='admin_add_cake'),
    path('admin-dashboard/cake/edit/<int:cake_id>/', views.admin_edit_cake, name='admin_edit_cake'),
    path('admin-dashboard/cake/delete/<int:cake_id>/', views.admin_delete_cake, name='admin_delete_cake'),
    path('admin-dashboard/category/add/', views.admin_add_category, name='admin_add_category'),
    path('admin-dashboard/category/delete/<int:cat_id>/', views.admin_delete_category, name='admin_delete_category'),
    path('admin-dashboard/order/update/<int:order_id>/', views.admin_update_order_status, name='admin_update_order_status'),
]