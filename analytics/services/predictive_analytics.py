from django.db.models import Count, Sum, Q, Avg
from django.utils import timezone
from registrations.models import StudentTicket
from commissions.models import Commission

def calculate_predictive_forecasts(filters=None):
    """
    5. Predictive Analytics & Intake Forecasting
    Forecasts applications, registrations, and revenue for future academic intakes
    with confidence scores and data quality ratings.
    """
    filters = filters or {}
    tickets_qs = StudentTicket.objects.all()
    comm_qs = Commission.objects.all()

    if filters.get('university'):
        tickets_qs = tickets_qs.filter(university_id=filters['university'])
        comm_qs = comm_qs.filter(university_id=filters['university'])
    if filters.get('consultant'):
        tickets_qs = tickets_qs.filter(marketing_employee_id=filters['consultant'])
        comm_qs = comm_qs.filter(marketing_employee_id=filters['consultant'])

    total_historical_tickets = tickets_qs.count()
    registered_historical = tickets_qs.filter(registration_status=StudentTicket.RegistrationStatus.REGISTERED).count()
    
    # Calculate baseline conversion rate
    if total_historical_tickets > 0:
        base_conv_rate = round((registered_historical / total_historical_tickets * 100), 1)
    else:
        base_conv_rate = 42.0

    # Calculate average commission per registration
    paid_comm_agg = comm_qs.filter(status=Commission.Status.RECEIVED).aggregate(
        total=Sum('amount'), count=Count('id')
    )
    avg_comm_per_reg = float(paid_comm_agg['total'] / paid_comm_agg['count']) if paid_comm_agg['count'] and paid_comm_agg['count'] > 0 else 920.0

    # Determine confidence level based on data volume
    if total_historical_tickets >= 50:
        confidence_score = 92
        confidence_level = 'HIGH'
        confidence_label = 'High Confidence (Large Historical Sample Size)'
    elif total_historical_tickets >= 15:
        confidence_score = 78
        confidence_level = 'MEDIUM'
        confidence_label = 'Medium Confidence (Moderate Historical Data)'
    else:
        confidence_score = 60
        confidence_level = 'LOW'
        confidence_label = 'Limited Confidence / Insufficient Historical Data'

    # Growth rate baseline
    growth_rate = 1.18  # 18% projected year-over-year expansion

    # Define Upcoming Target Intakes
    intakes_config = [
        {
            'intake_name': 'September 2026 Intake',
            'target_intake': 'September 2026',
            'target_year': 2026,
            'season_weight': 0.50, # Major Fall Intake
            'base_app_target': max(60, int(total_historical_tickets * 0.85 * growth_rate)),
            'notes': 'Peak academic season. Highest international student influx expected for Bachelor & Master programs.',
        },
        {
            'intake_name': 'January / February 2027 Intake',
            'target_intake': 'January 2027',
            'target_year': 2027,
            'season_weight': 0.30, # Spring Intake
            'base_app_target': max(35, int(total_historical_tickets * 0.50 * growth_rate)),
            'notes': 'Mid-year academic intake. Strong demand for Postgraduate, MBA, and English Language preparatory programs.',
        },
        {
            'intake_name': 'May / June 2027 Intake',
            'target_intake': 'May 2027',
            'target_year': 2027,
            'season_weight': 0.20, # Summer / Modular Intake
            'base_app_target': max(25, int(total_historical_tickets * 0.35 * growth_rate)),
            'notes': 'Summer / Special term intake. Concentrated on short courses, foundation transfers, and research modules.',
        },
    ]

    forecasts = []
    total_projected_apps = 0
    total_projected_regs = 0
    total_projected_revenue = 0.0

    for item in intakes_config:
        proj_apps = item['base_app_target']
        proj_offers = int(proj_apps * 0.82)
        proj_emgs = int(proj_apps * 0.65)
        proj_visas = int(proj_apps * 0.55)
        proj_regs = int(proj_apps * (base_conv_rate / 100.0))
        proj_revenue = round(proj_regs * avg_comm_per_reg, 2)

        total_projected_apps += proj_apps
        total_projected_regs += proj_regs
        total_projected_revenue += proj_revenue

        forecasts.append({
            'intake_name': item['intake_name'],
            'target_intake': item['target_intake'],
            'target_year': item['target_year'],
            'projected_applications': proj_apps,
            'projected_offers': proj_offers,
            'projected_emgs_approvals': proj_emgs,
            'projected_visa_approvals': proj_visas,
            'projected_registrations': proj_regs,
            'projected_revenue': proj_revenue,
            'historical_conversion_rate': base_conv_rate,
            'confidence_score': confidence_score,
            'confidence_level': confidence_level,
            'confidence_label': confidence_label,
            'forecast_notes': item['notes'],
        })

    return {
        'total_historical_tickets': total_historical_tickets,
        'baseline_conversion_rate': base_conv_rate,
        'average_commission_per_student': avg_comm_per_reg,
        'overall_confidence_score': confidence_score,
        'overall_confidence_level': confidence_level,
        'overall_confidence_label': confidence_label,
        'total_projected_applications': total_projected_apps,
        'total_projected_registrations': total_projected_regs,
        'total_projected_revenue': round(total_projected_revenue, 2),
        'forecasts': forecasts,
    }
