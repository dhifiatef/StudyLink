from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from .models import Student
from .forms import StudentForm
from accounts.models import User
from activity_logs.utils import log_activity

@login_required
def student_list(request):
    query = request.GET.get('q', '').strip()
    nationality = request.GET.get('nationality', '').strip()
    employee_id = request.GET.get('employee', '').strip()
    sort = request.GET.get('sort', '-created_at')

    students = Student.objects.select_related('created_by').all()

    # If marketing employee, can see own students or all based on requirement (Marketing users view/manage their students)
    if request.user.role == User.Roles.MARKETING_EMPLOYEE:
        # Marketing users see their own created or assigned students, but can search all
        pass

    if query:
        students = students.filter(
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(student_id__icontains=query) |
            Q(email__icontains=query) |
            Q(phone__icontains=query) |
            Q(passport_number__icontains=query)
        )
    if nationality:
        students = students.filter(nationality__iexact=nationality)
    if employee_id:
        students = students.filter(created_by_id=employee_id)

    # Sorting
    valid_sorts = {
        'newest': '-created_at',
        'oldest': 'created_at',
        'name_asc': 'first_name',
        'name_desc': '-first_name',
    }
    students = students.order_by(valid_sorts.get(sort, '-created_at'))

    paginator = Paginator(students, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    nationalities = Student.objects.values_list('nationality', flat=True).distinct()
    employees = User.objects.filter(role__in=[User.Roles.MARKETING_EMPLOYEE, User.Roles.MANAGER])

    return render(request, 'students/student_list.html', {
        'page_obj': page_obj,
        'query': query,
        'selected_nationality': nationality,
        'selected_employee': employee_id,
        'selected_sort': sort,
        'nationalities': nationalities,
        'employees': employees,
        'total_count': paginator.count,
    })

@login_required
def student_detail(request, pk):
    """Comprehensive Student Profile (Requirement 14)"""
    student = get_object_or_404(
        Student.objects.select_related('created_by').prefetch_related(
            'tickets__university',
            'tickets__program',
            'tickets__marketing_employee',
            'tickets__assigned_employee',
            'documents__uploaded_by',
            'commissions__university',
        ),
        pk=pk
    )
    tickets = student.tickets.all().order_by('-created_at')
    documents = student.documents.all().order_by('-uploaded_at')
    commissions = student.commissions.all().order_by('-created_at')

    return render(request, 'students/student_detail.html', {
        'student': student,
        'tickets': tickets,
        'documents': documents,
        'commissions': commissions,
    })

@login_required
def student_create(request):
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            student = form.save(commit=False)
            student.created_by = request.user
            student.save()
            log_activity(request.user, f'Created student profile for {student.full_name}', object_repr=student.student_id)
            messages.success(request, f'Student {student.full_name} ({student.student_id}) created successfully!')
            return redirect('students:student_detail', pk=student.pk)
    else:
        form = StudentForm()
    return render(request, 'students/student_form.html', {'form': form, 'title': 'Create New Student Profile'})

@login_required
def student_edit(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            log_activity(request.user, f'Updated student profile for {student.full_name}', object_repr=student.student_id)
            messages.success(request, f'Student {student.full_name} updated successfully.')
            return redirect('students:student_detail', pk=student.pk)
    else:
        form = StudentForm(instance=student)
    return render(request, 'students/student_form.html', {'form': form, 'student': student, 'title': f'Edit {student.full_name}'})

@login_required
def student_delete(request, pk):
    if not request.user.is_manager:
        messages.error(request, 'Only managers and admins can delete student profiles.')
        return redirect('students:student_list')
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        name = student.full_name
        code = student.student_id
        student.delete()
        log_activity(request.user, f'Deleted student {name} ({code})')
        messages.success(request, f'Student {name} was permanently deleted.')
        return redirect('students:student_list')
    return render(request, 'students/student_confirm_delete.html', {'student': student})
