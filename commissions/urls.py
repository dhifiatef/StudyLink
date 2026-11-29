from django.urls import path
from . import views

app_name = 'commissions'

urlpatterns = [
    path('', views.commission_list, name='commission_list'),
    path('<int:pk>/mark-received/', views.mark_received, name='mark_received'),
    path('<int:pk>/edit/', views.commission_edit, name='commission_edit'),
]
