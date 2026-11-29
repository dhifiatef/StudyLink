from django.urls import path
from . import views

app_name = 'analytics'

urlpatterns = [
    path('', views.analytics_dashboard, name='dashboard'),
    path('api/financial/', views.api_financial, name='api_financial'),
    path('api/funnel/', views.api_funnel, name='api_funnel'),
    path('api/demographics/', views.api_demographics, name='api_demographics'),
    path('api/programs/', views.api_programs, name='api_programs'),
    path('api/alerts/', views.api_alerts, name='api_alerts'),
    path('export/<str:dataset_type>/', views.export_analytics_view, name='export_csv'),
    path('alerts/<int:ticket_id>/resolve/', views.resolve_stagnant_alert, name='resolve_alert'),
]
