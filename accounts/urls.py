from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('register/', views.signup_view, name='register'),
    path('signup/', views.signup_view, name='signup'),
    path('logout/', views.logout_view, name='logout'),
    path('team/', views.team_management_view, name='team_management'),
    path('team/<int:user_id>/approve/', views.approve_user_status, name='approve_user_status'),
    path('team/<int:user_id>/toggle/', views.toggle_user_status, name='toggle_user_status'),
    path('team/<int:user_id>/reset-password/', views.reset_user_password, name='reset_user_password'),
    path('team/<int:user_id>/delete/', views.delete_user, name='delete_user'),
    path('profile/', views.profile_view, name='profile'),
]
