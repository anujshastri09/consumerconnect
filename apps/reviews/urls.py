from django.urls import path
from . import views

app_name = 'reviews'

urlpatterns = [
    path('leave/<int:order_pk>/', views.leave_review_view, name='leave'),
]
