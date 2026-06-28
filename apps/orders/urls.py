from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    path('', views.my_orders_view, name='my_orders'),
    path('place/<int:pk>/', views.place_order_view, name='place'),
    path('<int:pk>/', views.order_detail_view, name='detail'),
    path('<int:pk>/update/', views.update_order_status_view, name='update_status'),
]