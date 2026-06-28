from django.urls import path

#from consumerconnect.consumerconnect.apps.accounts.models import User, Follow
from .models import User, Follow
from apps.accounts.models import User, Follow

from . import views

app_name = 'accounts'

urlpatterns = [
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/<str:username>/', views.profile_view, name='profile'),
    path('profile/edit/me/', views.edit_profile_view, name='edit_profile'),
    path('follow/<str:username>/', views.toggle_follow_view, name='toggle_follow'),
]



    

