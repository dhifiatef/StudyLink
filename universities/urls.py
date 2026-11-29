from django.urls import path
from . import views

app_name = 'universities'

urlpatterns = [
    path('', views.university_list, name='university_list'),
    path('create/', views.university_create, name='university_create'),
    path('<int:pk>/', views.university_detail, name='university_detail'),
    path('<int:pk>/edit/', views.university_edit, name='university_edit'),
    path('programs/create/', views.program_create, name='program_create'),
    path('programs/create/<int:university_id>/', views.program_create, name='program_create_for_uni'),
    path('api/<int:university_id>/programs/', views.get_programs_by_university_json, name='api_programs'),
]
