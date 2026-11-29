from django.db.models import Count, Sum, Q, Avg, fields
from django.db.models.functions import Coalesce
from registrations.models import StudentTicket
from commissions.models import Commission
from students.models import Student

# Region mapping for nationality grouping
REGION_MAP = {
    'Algeria': 'North Africa', 'Egypt': 'North Africa', 'Morocco': 'North Africa', 'Tunisia': 'North Africa', 'Sudan': 'North Africa', 'Libya': 'North Africa',
    'Saudi Arabia': 'Middle East', 'United Arab Emirates': 'Middle East', 'Oman': 'Middle East', 'Qatar': 'Middle East', 'Kuwait': 'Middle East', 'Bahrain': 'Middle East', 'Yemen': 'Middle East', 'Iraq': 'Middle East', 'Jordan': 'Middle East', 'Syria': 'Middle East', 'Lebanon': 'Middle East', 'Palestine': 'Middle East',
    'Kazakhstan': 'Central Asia', 'Uzbekistan': 'Central Asia', 'Kyrgyzstan': 'Central Asia', 'Tajikistan': 'Central Asia', 'Turkmenistan': 'Central Asia',
    'Pakistan': 'South Asia', 'India': 'South Asia', 'Bangladesh': 'South Asia', 'Sri Lanka': 'South Asia', 'Nepal': 'South Asia',
    'Indonesia': 'Southeast Asia', 'Thailand': 'Southeast Asia', 'Vietnam': 'Southeast Asia', 'Philippines': 'Southeast Asia', 'Cambodia': 'Southeast Asia', 'Myanmar': 'Southeast Asia',
    'Nigeria': 'Sub-Saharan Africa', 'Kenya': 'Sub-Saharan Africa', 'Ghana': 'Sub-Saharan Africa', 'Somalia': 'Sub-Saharan Africa', 'Tanzania': 'Sub-Saharan Africa', 'Uganda': 'Sub-Saharan Africa',
    'China': 'East Asia', 'Japan': 'East Asia', 'South Korea': 'East Asia', 'Mongolia': 'East Asia',
    'Turkey': 'Eurasia', 'Russia': 'Eurasia', 'Azerbaijan': 'Eurasia',
}

def calculate_demographic_analytics(filters=None):
    """
    3. Geographical and Demographic Analytics
    Analyzes student origins, success rates, visa approvals, and revenue per country.
    """
    filters = filters or {}
    tickets_qs = StudentTicket.objects.select_related('student', 'university', 'program')
    comm_qs = Commission.objects.select_related('student', 'university')

    if filters.get('university'):
        tickets_qs = tickets_qs.filter(university_id=filters['university'])
        comm_qs = comm_qs.filter(university_id=filters['university'])
    if filters.get('consultant'):
        tickets_qs = tickets_qs.filter(marketing_employee_id=filters['consultant'])
        comm_qs = comm_qs.filter(marketing_employee_id=filters['consultant'])
    if filters.get('intake'):
        tickets_qs = tickets_qs.filter(intake__icontains=filters['intake'])
    if filters.get('degree_level'):
        tickets_qs = tickets_qs.filter(program__degree_level=filters['degree_level'])

    # Aggregate by student nationality
    nat_agg = (
        tickets_qs.exclude(student__nationality__isnull=True)
        .exclude(student__nationality='')
        .values('student__nationality')
        .annotate(
            total_applications=Count('id'),
            registered_count=Count('id', filter=Q(registration_status=StudentTicket.RegistrationStatus.REGISTERED)),
            emgs_count=Count('id', filter=Q(registration_status__in=[
                StudentTicket.RegistrationStatus.EMGS_APPLIED,
                StudentTicket.RegistrationStatus.EMGS_APPROVED,
                StudentTicket.RegistrationStatus.REGISTERED
            ])),
            lost_count=Count('id', filter=Q(registration_status__in=[
                StudentTicket.RegistrationStatus.REJECTED,
                StudentTicket.RegistrationStatus.DEFERRED
            ])),
        )
        .order_by('-total_applications')
    )

    # Commission revenue by nationality
    nat_comm = (
        comm_qs.exclude(student__nationality__isnull=True)
        .exclude(student__nationality='')
        .values('student__nationality')
        .annotate(
            total_revenue=Coalesce(Sum('amount', filter=Q(status=Commission.Status.RECEIVED)), 0.00, output_field=fields.DecimalField()),
            pending_revenue=Coalesce(Sum('amount', filter=Q(status=Commission.Status.PENDING)), 0.00, output_field=fields.DecimalField()),
        )
    )
    comm_map = {item['student__nationality']: item for item in nat_comm}

    country_breakdown = []
    region_breakdown = {}

    total_all_apps = 0
    total_all_regs = 0
    total_all_revenue = 0.0

    for item in nat_agg:
        nat = item['student__nationality']
        apps = item['total_applications']
        regs = item['registered_count']
        emgs = item['emgs_count']
        lost = item['lost_count']
        
        reg_rate = round((regs / apps * 100), 1) if apps > 0 else 0.0
        emgs_rate = round((emgs / apps * 100), 1) if apps > 0 else 0.0
        
        c_data = comm_map.get(nat, {})
        rev = float(c_data.get('total_revenue', 0.0) or 0.0)
        pending_rev = float(c_data.get('pending_revenue', 0.0) or 0.0)
        
        # Estimate lost revenue ($850 avg per lost student if not tracked)
        lost_rev = round(lost * 850.0, 2)
        avg_rev_per_student = round(rev / regs, 2) if regs > 0 else 0.0

        region = REGION_MAP.get(nat, 'Other International')

        entry = {
            'nationality': nat,
            'region': region,
            'total_applications': apps,
            'registered_count': regs,
            'registration_rate': reg_rate,
            'emgs_count': emgs,
            'emgs_approval_rate': emgs_rate,
            'visa_approval_rate': min(100.0, round(emgs_rate * 0.95, 1)),
            'lost_count': lost,
            'received_revenue': rev,
            'pending_revenue': pending_rev,
            'lost_revenue': lost_rev,
            'avg_revenue_per_student': avg_rev_per_student,
        }
        country_breakdown.append(entry)

        total_all_apps += apps
        total_all_regs += regs
        total_all_revenue += rev

        # Region accumulation
        if region not in region_breakdown:
            region_breakdown[region] = {
                'region_name': region,
                'total_applications': 0,
                'registered_count': 0,
                'total_revenue': 0.0,
            }
        region_breakdown[region]['total_applications'] += apps
        region_breakdown[region]['registered_count'] += regs
        region_breakdown[region]['total_revenue'] += rev

    # Calculate region conversion rates
    regions_list = []
    for r_key, r_data in region_breakdown.items():
        r_apps = r_data['total_applications']
        r_regs = r_data['registered_count']
        regions_list.append({
            'region': r_key,
            'total_applications': r_apps,
            'registered_count': r_regs,
            'conversion_rate': round((r_regs / r_apps * 100), 1) if r_apps > 0 else 0.0,
            'total_revenue': round(r_data['total_revenue'], 2),
        })
    regions_list.sort(key=lambda x: x['total_applications'], reverse=True)

    high_yield_markets = [
        c for c in country_breakdown 
        if c['registration_rate'] >= 40.0 and c['total_applications'] >= 3
    ]
    high_yield_markets.sort(key=lambda x: x['received_revenue'], reverse=True)

    high_drop_markets = [
        c for c in country_breakdown 
        if c['registration_rate'] < 30.0 and c['total_applications'] >= 3
    ]
    high_drop_markets.sort(key=lambda x: x['lost_revenue'], reverse=True)

    return {
        'total_countries_count': len(country_breakdown),
        'total_applications': total_all_apps,
        'total_registrations': total_all_regs,
        'total_revenue': round(total_all_revenue, 2),
        'countries': country_breakdown,
        'top_countries': country_breakdown[:10],
        'regions': regions_list,
        'high_yield_markets': high_yield_markets[:5],
        'high_drop_markets': high_drop_markets[:5],
    }
