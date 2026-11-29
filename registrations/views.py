from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse
from django.utils import timezone
from .models import StudentTicket, TicketStatusHistory
from .forms import StudentTicketCreateForm, TicketStatusUpdateForm, ReportIssueForm, MarkUrgentForm
from .services import create_ticket_with_timeline, update_ticket_stage
from students.models import Student
from universities.models import University, Program
from accounts.models import User
from documents.models import StudentDocument
from notifications.services import notify_user, notify_managers
from activity_logs.utils import log_activity

@login_required
def ticket_list(request):
    """Main Tickets Management view matching the UI mockup"""
    query = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', 'ALL').upper()
    emgs_filter = request.GET.get('emgs', 'ALL')
    uni_filter = request.GET.get('university', '')
    agent_filter = request.GET.get('agent', '')
    sort = request.GET.get('sort', '-created_at')

    tickets = StudentTicket.objects.select_related(
        'student', 'university', 'program', 'marketing_employee', 'assigned_employee', 'urgent_marked_by'
    ).prefetch_related('commission').all()

    if query:
        tickets = tickets.filter(
            Q(student__first_name__icontains=query) |
            Q(student__last_name__icontains=query) |
            Q(student__student_id__icontains=query) |
            Q(student__passport_number__icontains=query) |
            Q(ticket_id__icontains=query) |
            Q(marketing_employee__username__icontains=query) |
            Q(university__name__icontains=query) |
            Q(urgent_reason__icontains=query)
        )

    if status_filter == 'PENDING':
        tickets = tickets.filter(registration_status__in=[
            StudentTicket.RegistrationStatus.PENDING,
            StudentTicket.RegistrationStatus.IN_PROGRESS
        ])
    elif status_filter == 'URGENT':
        tickets = tickets.filter(priority=StudentTicket.Priority.URGENT)
    elif status_filter == 'COMPLETED':
        tickets = tickets.filter(registration_status=StudentTicket.RegistrationStatus.REGISTERED)
    elif status_filter == 'COMMISSION_RECEIVED':
        tickets = tickets.filter(commission_status=StudentTicket.CommissionStatus.RECEIVED)
    elif status_filter == 'COMMISSION_PENDING':
        tickets = tickets.filter(commission_status=StudentTicket.CommissionStatus.PENDING)

    if emgs_filter != 'ALL' and emgs_filter:
        tickets = tickets.filter(emgs_progress=emgs_filter)

    if uni_filter:
        tickets = tickets.filter(university_id=uni_filter)

    if agent_filter:
        tickets = tickets.filter(marketing_employee_id=agent_filter)

    sort_mapping = {
        'newest': '-created_at',
        'oldest': 'created_at',
        'urgent_first': '-priority',
        'commission_high': '-commission_amount',
        'commission_low': 'commission_amount',
    }
    tickets = tickets.order_by(sort_mapping.get(sort, '-created_at'))

    paginator = Paginator(tickets, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    all_count = StudentTicket.objects.count()
    pending_count = StudentTicket.objects.filter(registration_status__in=[
        StudentTicket.RegistrationStatus.PENDING,
        StudentTicket.RegistrationStatus.IN_PROGRESS
    ]).count()
    urgent_count = StudentTicket.objects.filter(priority=StudentTicket.Priority.URGENT).count()
    completed_count = StudentTicket.objects.filter(registration_status=StudentTicket.RegistrationStatus.REGISTERED).count()

    universities = University.objects.filter(is_active=True)
    agents = User.objects.filter(role__in=[User.Roles.MARKETING_EMPLOYEE, User.Roles.MANAGER])

    return render(request, 'registrations/ticket_list.html', {
        'page_obj': page_obj,
        'query': query,
        'status_filter': status_filter,
        'emgs_filter': emgs_filter,
        'selected_uni': uni_filter,
        'selected_agent': agent_filter,
        'selected_sort': sort,
        'all_count': all_count,
        'pending_count': pending_count,
        'urgent_count': urgent_count,
        'completed_count': completed_count,
        'universities': universities,
        'agents': agents,
    })

@login_required
def ticket_detail(request, pk):
    """Ticket Detail with Urgency banner, timeline stepper, document verification checklist, and status modals"""
    from documents.services import get_ticket_document_checklist
    from .forms import DocumentReviewForm

    ticket = get_object_or_404(
        StudentTicket.objects.select_related(
            'student', 'university', 'program', 'marketing_employee', 'assigned_employee', 'urgent_marked_by'
        ).prefetch_related('timeline__author', 'student__documents', 'commission'),
        pk=pk
    )
    timeline_steps = ticket.timeline.all().order_by('created_at')
    documents = ticket.student.documents.all().order_by('-uploaded_at')
    commission = getattr(ticket, 'commission', None)
    document_checklist = get_ticket_document_checklist(ticket)

    status_form = TicketStatusUpdateForm(initial={
        'application_status': ticket.application_status,
        'registration_status': ticket.registration_status,
        'emgs_progress': ticket.emgs_progress,
    })
    urgent_form = MarkUrgentForm(initial={'urgent_reason': ticket.urgent_reason})
    issue_form = ReportIssueForm()
    review_form = DocumentReviewForm()

    return render(request, 'registrations/ticket_detail.html', {
        'ticket': ticket,
        'timeline_steps': timeline_steps,
        'documents': documents,
        'document_checklist': document_checklist,
        'commission': commission,
        'status_form': status_form,
        'urgent_form': urgent_form,
        'issue_form': issue_form,
        'review_form': review_form,
    })

@login_required
def ticket_create(request):
    """Create Student Ticket with Study Level & Dynamic Document Uploads"""
    from documents.services import DOCUMENT_CATALOG

    if request.method == 'POST':
        form = StudentTicketCreateForm(request.POST, request.FILES)
        if form.is_valid():
            student = form.cleaned_data.get('existing_student')
            if not student:
                student = Student.objects.create(
                    first_name=form.cleaned_data['new_first_name'],
                    last_name=form.cleaned_data['new_last_name'],
                    email=form.cleaned_data['new_email'],
                    phone=form.cleaned_data['new_phone'],
                    passport_number=form.cleaned_data.get('new_passport', ''),
                    nationality=form.cleaned_data.get('new_nationality', 'Malaysia'),
                    created_by=request.user
                )

            study_level = form.cleaned_data.get('study_level', StudentTicket.StudyLevel.BACHELOR)
            study_field = form.cleaned_data.get('study_field', '')
            is_research_based = form.cleaned_data.get('is_research_based', False)

            university = form.cleaned_data['university']
            program = form.cleaned_data['program']
            intake = form.cleaned_data['intake']
            priority = form.cleaned_data['priority']
            commission_amount = form.cleaned_data.get('commission_amount')
            notes = form.cleaned_data.get('notes')

            ticket = create_ticket_with_timeline(
                student=student,
                university=university,
                program=program,
                intake=intake,
                marketing_employee=request.user,
                notes=notes,
                priority=priority,
                commission_amount=commission_amount,
                study_level=study_level,
                study_field=study_field,
                is_research_based=is_research_based
            )

            # 1. Handle Urgent Flagging
            if form.cleaned_data.get('is_urgent'):
                ticket.priority = StudentTicket.Priority.URGENT
                ticket.urgent_reason = form.cleaned_data.get('urgent_reason') or 'Marked urgent upon ticket creation.'
                ticket.urgent_marked_by = request.user
                ticket.urgent_marked_at = timezone.now()
                ticket.save()

                TicketStatusHistory.objects.create(
                    ticket=ticket,
                    stage='Marked as URGENT Priority',
                    status_badge='danger',
                    description=f'Urgent Note by {request.user.display_name}: {ticket.urgent_reason}',
                    author=request.user
                )

            assigned = form.cleaned_data.get('assigned_employee')
            if assigned:
                ticket.assigned_employee = assigned
                ticket.save()

            # 2. Handle Uploaded Discrete Student Documents
            uploaded_docs_count = 0
            for key, spec in DOCUMENT_CATALOG.items():
                uploaded_file = request.FILES.get(spec['field_name'])
                if uploaded_file:
                    StudentDocument.objects.create(
                        student=student,
                        ticket=ticket,
                        document_type=spec['type'],
                        title=f"{spec['label']} - {student.full_name}",
                        file=uploaded_file,
                        verification_status=StudentDocument.VerificationStatus.UPLOADED,
                        uploaded_by=request.user
                    )
                    uploaded_docs_count += 1

            # Other Supporting Document (if attached)
            other_file = request.FILES.get('doc_other_file')
            if other_file:
                other_title = form.cleaned_data.get('doc_other_title') or f'Supporting Document - {student.full_name}'
                StudentDocument.objects.create(
                    student=student,
                    ticket=ticket,
                    document_type=StudentDocument.DocType.OTHER,
                    title=other_title,
                    file=other_file,
                    verification_status=StudentDocument.VerificationStatus.UPLOADED,
                    uploaded_by=request.user
                )
                uploaded_docs_count += 1

            # Record timeline entry for document uploads
            if uploaded_docs_count > 0:
                TicketStatusHistory.objects.create(
                    ticket=ticket,
                    stage=f'{uploaded_docs_count} Student Document(s) Uploaded',
                    status_badge='info',
                    description=f'{uploaded_docs_count} document(s) uploaded for {ticket.get_study_level_display()} intake.',
                    author=request.user
                )

            messages.success(
                request,
                f'Student Application #{ticket.ticket_id} created successfully for {student.full_name}! '
                f'({uploaded_docs_count} document(s) securely uploaded)'
            )
            return redirect('registrations:ticket_detail', pk=ticket.pk)
        else:
            messages.error(request, 'Please correct the errors indicated below.')
    else:
        initial = {}
        student_id = request.GET.get('student_id')
        if student_id:
            try:
                initial['existing_student'] = Student.objects.get(pk=student_id)
            except Student.DoesNotExist:
                pass
        form = StudentTicketCreateForm(initial=initial)

    return render(request, 'registrations/ticket_form.html', {
        'form': form,
        'title': 'New Ticket: Apply for a Student',
        'universities': University.objects.filter(is_active=True),
    })

@login_required
def toggle_ticket_urgency(request, pk):
    """Mark ticket as urgent with detailed staff note, or clear urgency"""
    ticket = get_object_or_404(StudentTicket, pk=pk)
    
    if request.method == 'POST':
        action_type = request.POST.get('action_type', 'MARK_URGENT')
        
        if action_type == 'CLEAR_URGENT':
            ticket.priority = StudentTicket.Priority.NORMAL
            ticket.save()
            
            TicketStatusHistory.objects.create(
                ticket=ticket,
                stage='Urgent Flag Resolved / Normal Priority',
                status_badge='info',
                description=f'Urgent priority cleared by {request.user.display_name}. File processing continues normally.',
                author=request.user
            )
            log_activity(request.user, f'Cleared urgent flag on Ticket #{ticket.ticket_id}', object_repr=ticket.ticket_id)
            messages.info(request, f'Ticket #{ticket.ticket_id} marked as Normal priority.')
            return redirect('registrations:ticket_detail', pk=ticket.pk)

        form = MarkUrgentForm(request.POST)
        if form.is_valid():
            reason = form.cleaned_data['urgent_reason']
            ticket.priority = StudentTicket.Priority.URGENT
            ticket.urgent_reason = reason
            ticket.urgent_marked_by = request.user
            ticket.urgent_marked_at = timezone.now()
            ticket.save()

            TicketStatusHistory.objects.create(
                ticket=ticket,
                stage='🔥 Marked as URGENT for Fast-Track Processing',
                status_badge='danger',
                description=f'Urgent Note by {request.user.display_name} ({request.user.get_role_display()}): {reason}',
                author=request.user
            )

            log_activity(request.user, f'Marked Ticket #{ticket.ticket_id} as URGENT: {reason}', object_repr=ticket.ticket_id)

            # Notify assigned employee & registration officers
            recipients = set(filter(None, [ticket.marketing_employee, ticket.assigned_employee]))
            for r in recipients:
                if r != request.user:
                    notify_user(
                        recipient=r,
                        title=f'🔥 URGENT Action Required on Ticket #{ticket.ticket_id}',
                        message=f'{ticket.student.full_name}: {reason}',
                        notification_type='STATUS_CHANGE',
                        link=f'/registrations/tickets/{ticket.pk}/'
                    )

            messages.warning(request, f'Ticket #{ticket.ticket_id} has been marked as 🔥 URGENT. Team has been notified for immediate fast-track processing.')
        else:
            messages.error(request, 'Please provide an urgent processing reason/note.')
            
    return redirect('registrations:ticket_detail', pk=ticket.pk)

@login_required
def update_ticket_status(request, pk):
    """Handle Status Updates & Add Timeline Step"""
    ticket = get_object_or_404(StudentTicket, pk=pk)
    if request.method == 'POST':
        form = TicketStatusUpdateForm(request.POST)
        if form.is_valid():
            stage_title = form.cleaned_data['stage_title']
            app_status = form.cleaned_data.get('application_status')
            reg_status = form.cleaned_data.get('registration_status')
            emgs_progress = form.cleaned_data.get('emgs_progress')
            notes = form.cleaned_data.get('notes')

            update_ticket_stage(
                ticket=ticket,
                stage_name=stage_title,
                new_reg_status=reg_status,
                new_app_status=app_status,
                new_emgs=emgs_progress,
                notes=notes,
                user=request.user
            )
            messages.success(request, f'Ticket #{ticket.ticket_id} status updated to "{stage_title}".')
        else:
            messages.error(request, 'Error updating status. Please check all fields.')
    return redirect('registrations:ticket_detail', pk=ticket.pk)

@login_required
def report_ticket_issue(request, pk):
    """Reporting Issue modal action matching registration team mockup"""
    ticket = get_object_or_404(StudentTicket, pk=pk)
    if request.method == 'POST':
        form = ReportIssueForm(request.POST)
        if form.is_valid():
            issue_type = form.cleaned_data['issue_type']
            subject = form.cleaned_data['subject']
            details = form.cleaned_data['details']
            is_urgent = form.cleaned_data.get('is_urgent', False)

            if is_urgent:
                ticket.priority = StudentTicket.Priority.URGENT
                ticket.urgent_reason = f'[{issue_type}] {details}'
                ticket.urgent_marked_by = request.user
                ticket.urgent_marked_at = timezone.now()
                ticket.save()

            stage_name = f'Issue Reported: {subject}'
            TicketStatusHistory.objects.create(
                ticket=ticket,
                stage=stage_name,
                status_badge='danger',
                description=f'[{issue_type}] {details}',
                author=request.user
            )
            log_activity(request.user, f'Reported issue on Ticket #{ticket.ticket_id}: {subject}', object_repr=ticket.ticket_id)
            messages.warning(request, f'Issue reported on Ticket #{ticket.ticket_id}. Team has been alerted.')
        else:
            messages.error(request, 'Error submitting report.')
    return redirect('registrations:ticket_detail', pk=ticket.pk)
