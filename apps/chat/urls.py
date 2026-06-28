from django.urls import path
from . import views

app_name = 'chat'

urlpatterns = [
    path('', views.inbox_view, name='inbox'),
    path('<int:pk>/', views.conversation_view, name='conversation'),
    path('start/<str:username>/', views.start_conversation_view, name='start'),
]
