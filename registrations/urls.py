from django.urls import path
from . import views

app_name = 'registrations'

urlpatterns = [
    # Support both /registrations/ and /registrations/tickets/
    path('', views.ticket_list, name='ticket_index'),
    path('tickets/', views.ticket_list, name='ticket_list'),
    
    # Support both /registrations/create/ and /registrations/tickets/create/
    path('create/', views.ticket_create, name='ticket_create_direct'),
    path('tickets/create/', views.ticket_create, name='ticket_create'),
    
    # Details & Actions
    path('tickets/<int:pk>/', views.ticket_detail, name='ticket_detail'),
    path('<int:pk>/', views.ticket_detail, name='ticket_detail_direct'),
    path('tickets/<int:pk>/toggle-urgency/', views.toggle_ticket_urgency, name='toggle_urgency'),
    path('tickets/<int:pk>/update-status/', views.update_ticket_status, name='update_status'),
    path('tickets/<int:pk>/report-issue/', views.report_ticket_issue, name='report_issue'),
]
