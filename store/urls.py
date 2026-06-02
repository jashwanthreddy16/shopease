from django.urls import path
from . import views

urlpatterns = [
    # Catalog and Static pages
    path('', views.home_view, name='home'),
    path('product/<slug:slug>/', views.product_detail_view, name='product_detail'),
    path('about/', views.about_view, name='about'),
    path('contact/', views.contact_view, name='contact'),

    # Authentication
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Wishlist & Cart (AJAX-enabled where noted)
    path('wishlist/', views.wishlist_view, name='wishlist'),
    path('wishlist/toggle/<int:product_id>/', views.toggle_wishlist, name='toggle_wishlist'),
    path('cart/', views.cart_view, name='cart'),
    path('cart/add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/update/<int:item_id>/', views.update_cart_quantity, name='update_cart_quantity'),
    path('cart/remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),

    # Checkout & Success
    path('checkout/', views.checkout_view, name='checkout'),
    path('checkout/success/<str:order_id>/', views.order_success_view, name='order_success'),

    # Dashboards
    path('dashboard/', views.user_dashboard_view, name='dashboard'),
    path('admin-dashboard/', views.admin_dashboard_view, name='admin_dashboard'),
    path('admin-dashboard/product/add/', views.admin_add_product, name='admin_add_product'),
    path('admin-dashboard/product/edit/<int:id>/', views.admin_edit_product, name='admin_edit_product'),
    path('admin-dashboard/product/delete/<int:id>/', views.admin_delete_product, name='admin_delete_product'),
    path('admin-dashboard/order/update/<int:id>/', views.admin_update_order_status, name='admin_update_order_status'),
    path('admin-dashboard/user/toggle/<int:id>/', views.admin_toggle_user_status, name='admin_toggle_user_status'),
]
