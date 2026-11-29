import csv
from django.http import HttpResponse
from analytics.selectors import (
    get_financial_bi_data,
    get_funnel_bi_data,
    get_demographic_bi_data,
    get_program_bi_data,
    get_forecast_bi_data,
    get_alert_bi_data,
)

def export_analytics_csv(dataset_type, filters=None):
    """
    Generates CSV downloadable response for various analytics datasets.
    """
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="studylink_{dataset_type}_analytics.csv"'
    writer = csv.writer(response)

    if dataset_type == 'financial':
        data = get_financial_bi_data(filters, use_cache=False)
        writer.writerow(['University Name', 'City', 'Country', 'Avg Payout Days', 'Total Commissions', 'Paid Commissions', 'Overdue Count', 'Total Revenue ($)', 'Pending Revenue ($)'])
        for u in data.get('payout_analytics', {}).get('universities', []):
            writer.writerow([
                u['university_name'],
                u['city'],
                u['country'],
                u['average_payout_days'],
                u['total_commissions'],
                u['paid_commissions'],
                u['overdue_commissions'],
                f"{u['total_revenue']:.2f}",
                f"{u['pending_revenue']:.2f}",
            ])

    elif dataset_type == 'funnel':
        data = get_funnel_bi_data(filters, use_cache=False)
        writer.writerow(['Stage Order', 'Stage Name', 'Students Count', 'Conversion Rate (%)', 'Drop-off Count', 'Drop-off Rate (%)', 'Avg Duration (Days)', 'SLA (Days)', 'Is Bottleneck'])
        for s in data.get('stages', []):
            writer.writerow([
                s['stage_order'],
                s['stage_name'],
                s['count'],
                f"{s['conversion_rate']}%",
                s['drop_off_count'],
                f"{s['drop_off_rate']}%",
                s['average_duration_days'],
                s['sla_days'],
                'YES' if s['is_bottleneck'] else 'NO',
            ])

    elif dataset_type == 'demographics':
        data = get_demographic_bi_data(filters, use_cache=False)
        writer.writerow(['Nationality', 'Region', 'Total Applications', 'Registered Count', 'Conversion Rate (%)', 'EMGS Approval Rate (%)', 'Visa Approval Rate (%)', 'Received Revenue ($)', 'Lost Revenue ($)'])
        for c in data.get('countries', []):
            writer.writerow([
                c['nationality'],
                c['region'],
                c['total_applications'],
                c['registered_count'],
                f"{c['registration_rate']}%",
                f"{c['emgs_approval_rate']}%",
                f"{c['visa_approval_rate']}%",
                f"{c['received_revenue']:.2f}",
                f"{c['lost_revenue']:.2f}",
            ])

    elif dataset_type == 'programs':
        data = get_program_bi_data(filters, use_cache=False)
        writer.writerow(['Program Name', 'Degree Level', 'University', 'Total Applications', 'Registered Count', 'Conversion Rate (%)', 'Total Revenue ($)', 'Lost Revenue ($)', 'Health Status'])
        for p in data.get('programs', []):
            writer.writerow([
                p['program_name'],
                p['degree_level'],
                p['university_name'],
                p['total_applications'],
                p['registered_count'],
                f"{p['conversion_rate']}%",
                f"{p['total_revenue']:.2f}",
                f"{p['lost_revenue']:.2f}",
                p['health_label'],
            ])

    elif dataset_type == 'alerts':
        data = get_alert_bi_data(filters, use_cache=False)
        writer.writerow(['Ticket ID', 'Student Name', 'University', 'Consultant', 'Stage', 'Days Inactive', 'Priority', 'Trigger Reason', 'Recommended Action'])
        for a in data.get('alerts', []):
            writer.writerow([
                a['ticket_id'],
                a['student_name'],
                a['university_name'],
                a['consultant_name'],
                a['current_stage'],
                a['days_inactive'],
                a['priority'],
                a['trigger_reason'],
                a['recommended_action'],
            ])

    return response
