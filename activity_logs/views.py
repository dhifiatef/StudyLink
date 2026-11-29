from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from accounts.decorators import manager_required
from .models import ActivityLog

@login_required
@manager_required
def activity_log_list(request):
    logs_qs = ActivityLog.objects.select_related('user').all()
    
    query = request.GET.get('q', '').strip()
    if query:
        logs_qs = logs_qs.filter(action__icontains=query) | logs_qs.filter(object_repr__icontains=query) | logs_qs.filter(user__username__icontains=query)

    paginator = Paginator(logs_qs, 25)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'activity_logs/log_list.html', {
        'page_obj': page_obj,
        'query': query,
    })
