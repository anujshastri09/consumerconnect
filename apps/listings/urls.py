from django.urls import path
from . import views

app_name = 'listings'

urlpatterns = [
    path('', views.home_view, name='home'),
    path('create/', views.create_listing_view, name='create'),
    path('<int:pk>/', views.listing_detail_view, name='detail'),
    path('<int:pk>/edit/', views.edit_listing_view, name='edit'),
    path('<int:pk>/delete/', views.delete_listing_view, name='delete'),
    path('<int:pk>/wishlist/', views.toggle_wishlist_view, name='toggle_wishlist'),
    path('wishlist/', views.wishlist_view, name='wishlist'),
    path('my-listings/', views.my_listings_view, name='my_listings'),
]


