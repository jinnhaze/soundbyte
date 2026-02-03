from django.urls import path
from . import views 

urlpatterns = [
    path('', views.home, name='home'),
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('product/<int:pk>/', views.product_detail, name='product_detail'),
    path('add-to-cart/<int:pk>/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.cart_summary, name='cart_summary'),
    path('cart/update/<int:pk>/<str:action>/', views.update_cart_quantity, name='update_cart'),
path('cart/remove/<int:pk>/', views.remove_from_cart, name='remove_item'),
path('checkout/', views.checkout, name='checkout'),
path('orders/', views.order_history, name='order_history'),
path('account-details/', views.account_details, name='account_details'),

]

