import os
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import FileResponse, Http404, JsonResponse
from .models import StudentDocument
from .forms import StudentDocumentUploadForm
from .services import verify_document, DOCUMENT_CATALOG
from students.models import Student
from registrations.models import StudentTicket, TicketStatusHistory
from activity_logs.utils import log_activity

@login_required
def document_upload(request):
    if request.method == 'POST':
        form = StudentDocumentUploadForm(request.POST, request.FILES)
        if form.is_valid():
            doc = form.save(commit=False)
            doc.uploaded_by = request.user
            doc.verification_status = StudentDocument.VerificationStatus.UPLOADED
            doc.rejection_reason = None
            doc.save()

            if doc.ticket:
                TicketStatusHistory.objects.create(
                    ticket=doc.ticket,
                    stage='Document Uploaded',
                    status_badge='info',
                    description=f'Uploaded {doc.get_document_type_display()} ({doc.title}).',
                    author=request.user
                )

            log_activity(request.user, f'Uploaded document {doc.title} for student {doc.student.full_name}', object_repr=str(doc))
            messages.success(request, f'Document "{doc.title}" uploaded successfully!')
            
            if doc.ticket:
                return redirect('registrations:ticket_detail', pk=doc.ticket.pk)
            return redirect('students:student_detail', pk=doc.student.pk)
        else:
            messages.error(request, 'Failed to upload document. Please check the file format and size.')
            
    return redirect('students:student_list')

@login_required
def document_verify_action(request, pk):
    """Admin / Staff verification endpoint to Approve, Reject, or Request Re-upload"""
    doc = get_object_or_404(StudentDocument, pk=pk)
    if request.method == 'POST':
        action = request.POST.get('action', '').upper()
        rejection_reason = request.POST.get('rejection_reason', '').strip()
        notes = request.POST.get('notes', '').strip()

        if action not in ['APPROVE', 'REJECT', 'REQUEST_REUPLOAD', 'UNDER_REVIEW']:
            messages.error(request, 'Invalid verification action.')
            if doc.ticket:
                return redirect('registrations:ticket_detail', pk=doc.ticket.pk)
            return redirect('students:student_detail', pk=doc.student.pk)

        if action in ['REJECT', 'REQUEST_REUPLOAD'] and not rejection_reason:
            messages.error(request, 'Please provide a clear reason or instructions for the student.')
            if doc.ticket:
                return redirect('registrations:ticket_detail', pk=doc.ticket.pk)
            return redirect('students:student_detail', pk=doc.student.pk)

        verify_document(
            document=doc,
            action=action,
            user=request.user,
            rejection_reason=rejection_reason,
            notes=notes
        )

        log_activity(request.user, f'Verified document {doc.title}: {action}', object_repr=str(doc))
        action_name = {'APPROVE': 'approved', 'REJECT': 'rejected', 'REQUEST_REUPLOAD': 'marked for re-upload'}.get(action, 'updated')
        messages.success(request, f'Document "{doc.title}" has been {action_name}.')

        if doc.ticket:
            return redirect('registrations:ticket_detail', pk=doc.ticket.pk)
        return redirect('students:student_detail', pk=doc.student.pk)

    return redirect('students:student_list')

@login_required
def document_replace(request, pk):
    """Replace an existing rejected or outdated document with a fresh upload"""
    doc = get_object_or_404(StudentDocument, pk=pk)
    if request.method == 'POST':
        new_file = request.FILES.get('file')
        if not new_file:
            messages.error(request, 'Please select a replacement file.')
            if doc.ticket:
                return redirect('registrations:ticket_detail', pk=doc.ticket.pk)
            return redirect('students:student_detail', pk=doc.student.pk)

        try:
            # Delete old file from storage
            if doc.file and os.path.exists(doc.file.path):
                os.remove(doc.file.path)
        except Exception:
            pass

        doc.file = new_file
        doc.file_size_bytes = new_file.size
        doc.verification_status = StudentDocument.VerificationStatus.UPLOADED
        doc.rejection_reason = None
        doc.uploaded_by = request.user
        doc.is_verified = False
        doc.save()

        if doc.ticket:
            TicketStatusHistory.objects.create(
                ticket=doc.ticket,
                stage=f'Document Re-uploaded: {doc.title}',
                status_badge='info',
                description=f'New replacement file uploaded for {doc.get_document_type_display()}. Status reset to Uploaded.',
                author=request.user
            )

        log_activity(request.user, f'Replaced document file for {doc.title}', object_repr=str(doc))
        messages.success(request, f'Replacement file for "{doc.title}" uploaded successfully!')

        if doc.ticket:
            return redirect('registrations:ticket_detail', pk=doc.ticket.pk)
        return redirect('students:student_detail', pk=doc.student.pk)

    return redirect('students:student_list')

@login_required
def document_download(request, pk):
    doc = get_object_or_404(StudentDocument, pk=pk)
    if not doc.file or not os.path.exists(doc.file.path):
        raise Http404('File not found on server.')
    log_activity(request.user, f'Downloaded document {doc.title}', object_repr=str(doc))
    return FileResponse(open(doc.file.path, 'rb'), as_attachment=True, filename=os.path.basename(doc.file.name))

@login_required
def document_delete(request, pk):
    doc = get_object_or_404(StudentDocument, pk=pk)
    student_id = doc.student.pk
    ticket_id = doc.ticket.pk if doc.ticket else None
    
    if request.method == 'POST':
        title = doc.title
        doc.file.delete(save=False)
        doc.delete()
        log_activity(request.user, f'Deleted document {title}')
        messages.success(request, f'Document "{title}" was deleted.')
        if ticket_id:
            return redirect('registrations:ticket_detail', pk=ticket_id)
        return redirect('students:student_detail', pk=student_id)
    return render(request, 'documents/document_confirm_delete.html', {'document': doc})
