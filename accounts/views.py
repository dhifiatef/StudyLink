from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Count
from .models import User
from .forms import LoginForm, SignUpForm, TeamAccountCreationForm, UserProfileForm
from .decorators import manager_required, super_admin_required
from activity_logs.utils import log_activity
from notifications.services import notify_managers

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard:index')
    
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            user = form.cleaned_data['user']
            login(request, user)
            
            if not form.cleaned_data.get('remember_me'):
                request.session.set_expiry(0)
            else:
                request.session.set_expiry(86400 * 30)
            
            log_activity(user, 'Logged in to system', object_repr=str(user), ip=request.META.get('REMOTE_ADDR'))
            messages.success(request, f'Welcome back, {user.display_name}!')

            next_url = request.GET.get('next')
            if next_url:
                return redirect(next_url)
            if user.role == User.Roles.SUPER_ADMIN:
                return redirect('dashboard:index')
            elif user.role == User.Roles.MARKETING_EMPLOYEE:
                return redirect('registrations:ticket_list')
            elif user.role == User.Roles.REGISTRATION_STAFF:
                return redirect('registrations:ticket_list')
            return redirect('dashboard:index')
    else:
        form = LoginForm()

    return render(request, 'accounts/login.html', {'form': form})


def signup_view(request):
    """Public Sign Up: Creates account in database, saves it, and logs user in immediately"""
    if request.user.is_authenticated:
        return redirect('dashboard:index')

    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            new_user = form.save()
            log_activity(new_user, f'New account registered: {new_user.username} ({new_user.get_role_display()})', object_repr=str(new_user))
            
            # Automatically authenticate and log in the new user
            login(request, new_user)
            messages.success(
                request,
                f'Account for {new_user.username} created successfully! Welcome to Study Link Platform.'
            )

            # Role redirection
            if new_user.role == User.Roles.MARKETING_EMPLOYEE:
                return redirect('registrations:ticket_list')
            elif new_user.role == User.Roles.REGISTRATION_STAFF:
                return redirect('registrations:ticket_list')
            return redirect('dashboard:index')
        else:
            messages.error(request, 'Please correct the errors in the registration form.')
    else:
        form = SignUpForm()

    return render(request, 'accounts/register.html', {'form': form})


def logout_view(request):
    if request.user.is_authenticated:
        log_activity(request.user, 'Logged out from system', ip=request.META.get('REMOTE_ADDR'))
    logout(request)
    messages.info(request, 'You have been logged out safely.')
    return redirect('accounts:login')


@login_required
@manager_required
def team_management_view(request):
    """Admin / Manager view matching the Account Management mockup"""
    users = User.objects.all().order_by('-date_joined')
    marketing_count = User.objects.filter(role=User.Roles.MARKETING_EMPLOYEE, is_active=True).count()
    registration_count = User.objects.filter(role=User.Roles.REGISTRATION_STAFF, is_active=True).count()
    manager_count = User.objects.filter(role=User.Roles.MANAGER, is_active=True).count()
    admin_count = User.objects.filter(role=User.Roles.SUPER_ADMIN, is_active=True).count()

    if request.method == 'POST':
        if not request.user.is_super_admin:
            messages.error(request, 'Only Super Admins can add or modify employee accounts.')
            return redirect('accounts:team_management')
        
        form = TeamAccountCreationForm(request.POST)
        if form.is_valid():
            new_user = form.save()
            log_activity(request.user, f'Created team account {new_user.username}', object_repr=str(new_user))
            messages.success(request, f'Team account {new_user.username} ({new_user.get_role_display()}) created successfully!')
            return redirect('accounts:team_management')
        else:
            messages.error(request, 'Please correct the errors in the form.')
    else:
        form = TeamAccountCreationForm()

    context = {
        'form': form,
        'users': users,
        'marketing_count': marketing_count,
        'registration_count': registration_count,
        'manager_count': manager_count,
        'admin_count': admin_count,
        'total_staff': users.filter(is_active=True).count()
    }
    return render(request, 'accounts/team_management.html', context)


@login_required
@super_admin_required
def approve_user_status(request, user_id):
    """1-Click Approve account"""
    user_to_approve = get_object_or_404(User, pk=user_id)
    user_to_approve.is_approved = True
    user_to_approve.is_active = True
    user_to_approve.save()
    log_activity(request.user, f'Approved user account {user_to_approve.username}', object_repr=str(user_to_approve))
    messages.success(request, f'Account for {user_to_approve.display_name} has been activated!')
    return redirect('accounts:team_management')


@login_required
@super_admin_required
def toggle_user_status(request, user_id):
    user_to_toggle = get_object_or_404(User, pk=user_id)
    if user_to_toggle == request.user:
        messages.error(request, 'You cannot disable your own account.')
        return redirect('accounts:team_management')
    
    user_to_toggle.is_active = not user_to_toggle.is_active
    user_to_toggle.save()
    status_str = 'enabled' if user_to_toggle.is_active else 'disabled'
    log_activity(request.user, f'{status_str.capitalize()} account for {user_to_toggle.username}', object_repr=str(user_to_toggle))
    messages.success(request, f'Account for {user_to_toggle.display_name} has been {status_str}.')
    return redirect('accounts:team_management')


@login_required
@super_admin_required
def reset_user_password(request, user_id):
    user_to_reset = get_object_or_404(User, pk=user_id)
    if request.method == 'POST':
        new_password = request.POST.get('new_password')
        if new_password and len(new_password) >= 6:
            user_to_reset.set_password(new_password)
            user_to_reset.save()
            log_activity(request.user, f'Reset password for user {user_to_reset.username}', object_repr=str(user_to_reset))
            messages.success(request, f'Password for {user_to_reset.display_name} was reset successfully.')
        else:
            messages.error(request, 'Password must be at least 6 characters.')
    return redirect('accounts:team_management')


@login_required
@super_admin_required
def delete_user(request, user_id):
    user_to_delete = get_object_or_404(User, pk=user_id)
    if user_to_delete == request.user:
        messages.error(request, 'You cannot delete your own account.')
        return redirect('accounts:team_management')
    
    username = user_to_delete.username
    user_to_delete.delete()
    log_activity(request.user, f'Deleted account {username}')
    messages.success(request, f'Account {username} has been permanently deleted.')
    return redirect('accounts:team_management')


@login_required
def profile_view(request):
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            log_activity(request.user, 'Updated profile details')
            messages.success(request, 'Your profile has been updated successfully!')
            return redirect('accounts:profile')
    else:
        form = UserProfileForm(instance=request.user)
    return render(request, 'accounts/profile.html', {'form': form})
