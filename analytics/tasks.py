from django.utils import timezone
from django.db import transaction
from analytics.models import (
    UniversityCommissionAnalytics,
    RevenueLossAnalytics,
    FunnelStageAnalytics,
    NationalityAnalytics,
    ProgramAnalytics,
    IntakeForecast,
    StagnantAlertRecord
)
from analytics.services.financial_analytics import (
    calculate_commission_payout_analytics,
    calculate_revenue_loss_analytics
)
from analytics.services.funnel_analytics import calculate_funnel_analytics
from analytics.services.demographic_analytics import calculate_demographic_analytics
from analytics.services.program_analytics import calculate_program_analytics
from analytics.services.predictive_analytics import calculate_predictive_forecasts
from analytics.services.alert_analytics import calculate_stagnant_ticket_alerts
from universities.models import University
from registrations.models import StudentTicket

@transaction.atomic
def run_all_bi_aggregations():
    """
    Background Task / Management runner to compute and store BI summary tables.
    """
    timestamp = timezone.now()
    
    # 1. Aggregate University Commission Analytics
    fin_data = calculate_commission_payout_analytics()
    for u in fin_data.get('universities', []):
        try:
            uni_obj = University.objects.get(id=u['university_id'])
            UniversityCommissionAnalytics.objects.update_or_create(
                university=uni_obj,
                period='ALL',
                defaults={
                    'total_commissions': u['total_commissions'],
                    'paid_commissions': u['paid_commissions'],
                    'pending_commissions': u['pending_commissions'],
                    'overdue_commissions': u['overdue_commissions'],
                    'average_payout_days': u['average_payout_days'],
                    'received_revenue': u['total_revenue'],
                    'expected_revenue': u['total_revenue'] + u['pending_revenue'],
                }
            )
        except University.DoesNotExist:
            continue

    # 2. Aggregate Funnel Stages
    funnel_data = calculate_funnel_analytics()
    for stage in funnel_data.get('stages', []):
        FunnelStageAnalytics.objects.update_or_create(
            stage_key=stage['stage_key'],
            period='ALL',
            defaults={
                'stage_name': stage['stage_name'],
                'stage_order': stage['stage_order'],
                'total_entered': stage['count'],
                'conversion_rate': stage['conversion_rate'],
                'drop_off_rate': stage['drop_off_rate'],
                'average_duration_days': stage['average_duration_days'],
                'median_duration_days': stage['median_duration_days'],
            }
        )

    # 3. Aggregate Demographics
    demo_data = calculate_demographic_analytics()
    for c in demo_data.get('countries', []):
        NationalityAnalytics.objects.update_or_create(
            nationality=c['nationality'],
            period='ALL',
            defaults={
                'total_applications': c['total_applications'],
                'registered_count': c['registered_count'],
                'registration_rate': c['registration_rate'],
                'emgs_approved_count': c['emgs_count'],
                'total_revenue': c['received_revenue'],
                'lost_revenue': c['lost_revenue'],
            }
        )

    # 4. Aggregate Programs
    prog_data = calculate_program_analytics()
    for p in prog_data.get('programs', []):
        ProgramAnalytics.objects.update_or_create(
            program_name=p['program_name'],
            period='ALL',
            defaults={
                'degree_level': p['degree_level'],
                'total_applications': p['total_applications'],
                'registered_count': p['registered_count'],
                'conversion_rate': p['conversion_rate'],
                'total_revenue': p['total_revenue'],
                'lost_revenue': p['lost_revenue'],
                'avg_processing_days': p['avg_processing_days'],
            }
        )

    # 5. Aggregate Forecasts
    fc_data = calculate_predictive_forecasts()
    for fc in fc_data.get('forecasts', []):
        IntakeForecast.objects.update_or_create(
            intake_name=fc['intake_name'],
            target_year=fc['target_year'],
            defaults={
                'target_intake': fc['target_intake'],
                'projected_applications': fc['projected_applications'],
                'projected_offers': fc['projected_offers'],
                'projected_emgs_approvals': fc['projected_emgs_approvals'],
                'projected_visa_approvals': fc['projected_visa_approvals'],
                'projected_registrations': fc['projected_registrations'],
                'projected_revenue': fc['projected_revenue'],
                'historical_conversion_rate': fc['historical_conversion_rate'],
                'confidence_score': fc['confidence_score'],
                'confidence_level': fc['confidence_level'],
                'forecast_notes': fc['forecast_notes'],
            }
        )

    # 6. Refresh Stagnant Alerts
    alert_data = calculate_stagnant_ticket_alerts()
    for alert in alert_data.get('alerts', []):
        try:
            ticket = StudentTicket.objects.get(id=alert['ticket_pk'])
            StagnantAlertRecord.objects.update_or_create(
                ticket=ticket,
                defaults={
                    'student_name': alert['student_name'],
                    'university_name': alert['university_name'],
                    'consultant_name': alert['consultant_name'],
                    'current_stage': alert['current_stage'],
                    'days_inactive': alert['days_inactive'],
                    'priority': alert['priority'],
                    'trigger_reason': alert['trigger_reason'],
                    'recommended_action': alert['recommended_action'],
                    'is_resolved': False,
                }
            )
        except StudentTicket.DoesNotExist:
            continue

    return {
        'status': 'SUCCESS',
        'timestamp': timestamp.isoformat(),
        'universities_aggregated': len(fin_data.get('universities', [])),
        'funnel_stages_aggregated': len(funnel_data.get('stages', [])),
        'nationalities_aggregated': len(demo_data.get('countries', [])),
        'forecasts_generated': len(fc_data.get('forecasts', [])),
        'alerts_flagged': alert_data.get('total_alerts', 0),
    }
