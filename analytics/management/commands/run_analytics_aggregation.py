from django.core.management.base import BaseCommand
from analytics.tasks import run_all_bi_aggregations

class Command(BaseCommand):
    help = 'Aggregates business intelligence, funnel, demographic, and financial summary tables.'

    def handle(self, *args, **options):
        self.stdout.write(self.style.NOTICE('Starting Advanced BI Analytics Aggregation...'))
        result = run_all_bi_aggregations()
        self.stdout.write(self.style.SUCCESS(
            f"Successfully updated BI Aggregations:\n"
            f" - Universities: {result['universities_aggregated']}\n"
            f" - Funnel Stages: {result['funnel_stages_aggregated']}\n"
            f" - Nationalities: {result['nationalities_aggregated']}\n"
            f" - Forecasts: {result['forecasts_generated']}\n"
            f" - Stagnant Alerts: {result['alerts_flagged']}"
        ))
