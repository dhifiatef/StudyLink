from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.http import JsonResponse
from accounts.decorators import manager_required
from .models import University, Program
from .forms import UniversityForm, ProgramForm
from activity_logs.utils import log_activity

@login_required
def university_list(request):
    query = request.GET.get('q', '').strip()
    country = request.GET.get('country', '').strip()
    inst_type = request.GET.get('type', '').strip()

    universities = University.objects.annotate(
        prog_count=Count('programs', filter=Q(programs__is_active=True)),
        ticket_count=Count('tickets')
    ).all()

    if query:
        universities = universities.filter(Q(name__icontains=query) | Q(code__icontains=query) | Q(city__icontains=query))
    if country:
        universities = universities.filter(country__iexact=country)
    if inst_type:
        universities = universities.filter(institution_type=inst_type)

    paginator = Paginator(universities, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    countries = University.objects.values_list('country', flat=True).distinct()

    return render(request, 'universities/university_list.html', {
        'page_obj': page_obj,
        'query': query,
        'selected_country': country,
        'selected_type': inst_type,
        'countries': countries,
        'types': University.InstitutionType.choices,
    })

@login_required
def university_detail(request, pk):
    university = get_object_or_404(University.objects.prefetch_related('programs', 'commission_rules'), pk=pk)
    programs = university.programs.all()
    tickets = university.tickets.select_related('student', 'marketing_employee').order_by('-created_at')[:10]
    return render(request, 'universities/university_detail.html', {
        'university': university,
        'programs': programs,
        'tickets': tickets,
    })

@login_required
@manager_required
def university_create(request):
    if request.method == 'POST':
        form = UniversityForm(request.POST, request.FILES)
        if form.is_valid():
            university = form.save()
            log_activity(request.user, f'Added university {university.name}', object_repr=str(university))
            messages.success(request, f'University {university.name} created successfully.')
            return redirect('universities:university_detail', pk=university.pk)
    else:
        form = UniversityForm()
    return render(request, 'universities/university_form.html', {'form': form, 'title': 'Add University or Institute'})

@login_required
@manager_required
def university_edit(request, pk):
    university = get_object_or_404(University, pk=pk)
    if request.method == 'POST':
        form = UniversityForm(request.POST, request.FILES, instance=university)
        if form.is_valid():
            form.save()
            log_activity(request.user, f'Updated university {university.name}', object_repr=str(university))
            messages.success(request, f'University {university.name} updated successfully.')
            return redirect('universities:university_detail', pk=university.pk)
    else:
        form = UniversityForm(instance=university)
    return render(request, 'universities/university_form.html', {'form': form, 'university': university, 'title': f'Edit {university.name}'})

@login_required
@manager_required
def program_create(request, university_id=None):
    initial = {}
    if university_id:
        initial['university'] = university_id

    if request.method == 'POST':
        form = ProgramForm(request.POST)
        if form.is_valid():
            prog = form.save()
            log_activity(request.user, f'Added program {prog.name} to {prog.university.name}', object_repr=str(prog))
            messages.success(request, f'Program {prog.name} added successfully.')
            return redirect('universities:university_detail', pk=prog.university.pk)
    else:
        form = ProgramForm(initial=initial)
    return render(request, 'universities/program_form.html', {'form': form, 'title': 'Add Academic Program'})

@login_required
def get_programs_by_university_json(request, university_id):
    """AJAX endpoint for dynamic chained dropdowns in ticket forms"""
    programs = Program.objects.filter(university_id=university_id, is_active=True).values('id', 'name', 'degree_level', 'tuition_fee', 'currency')
    return JsonResponse(list(programs), safe=False)
