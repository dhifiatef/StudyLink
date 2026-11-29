from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import redirect
import accounts.views as account_views

urlpatterns = [
    path('', lambda request: redirect('accounts:login'), name='root'),
    path('login/', account_views.login_view, name='direct_login'),
    path('register/', account_views.signup_view, name='direct_register'),
    path('signup/', account_views.signup_view, name='direct_signup'),
    path('apply/', lambda request: redirect('registrations:ticket_create'), name='direct_apply'),
    path('tickets/', lambda request: redirect('registrations:ticket_list'), name='direct_tickets'),
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('dashboard/', include('dashboard.urls')),
    path('students/', include('students.urls')),
    path('universities/', include('universities.urls')),
    path('registrations/', include('registrations.urls')),
    path('commissions/', include('commissions.urls')),
    path('documents/', include('documents.urls')),
    path('analytics/', include('analytics.urls')),
    path('notifications/', include('notifications.urls')),
    path('reports/', include('reports.urls')),
    path('logs/', include('activity_logs.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0])

handler400 = 'core.views.custom_bad_request_view'
handler403 = 'core.views.custom_permission_denied_view'
handler404 = 'core.views.custom_page_not_found_view'
handler500 = 'core.views.custom_error_view'
