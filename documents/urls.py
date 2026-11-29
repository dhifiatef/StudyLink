from django.urls import path
from . import views

app_name = 'documents'

urlpatterns = [
    path('upload/', views.document_upload, name='upload'),
    path('<int:pk>/download/', views.document_download, name='download'),
    path('<int:pk>/delete/', views.document_delete, name='delete'),
    path('<int:pk>/verify/', views.document_verify_action, name='verify_action'),
    path('<int:pk>/replace/', views.document_replace, name='replace'),
]
