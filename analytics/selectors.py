import json
import hashlib
from django.core.cache import cache
from analytics.services.financial_analytics import (
    calculate_commission_payout_analytics,
    calculate_revenue_loss_analytics
)
from analytics.services.funnel_analytics import calculate_funnel_analytics
from analytics.services.demographic_analytics import calculate_demographic_analytics
from analytics.services.program_analytics import calculate_program_analytics
from analytics.services.predictive_analytics import calculate_predictive_forecasts
from analytics.services.alert_analytics import calculate_stagnant_ticket_alerts

CACHE_TTL = 300  # 5 minutes cache

def _generate_cache_key(prefix, filters=None):
    if not filters:
        return f"bi_analytics_{prefix}_all"
    filter_str = json.dumps(filters, sort_keys=True, default=str)
    filter_hash = hashlib.md5(filter_str.encode('utf-8')).hexdigest()[:12]
    return f"bi_analytics_{prefix}_{filter_hash}"

def get_financial_bi_data(filters=None, use_cache=True):
    cache_key = _generate_cache_key("financial", filters)
    if use_cache:
        cached = cache.get(cache_key)
        if cached is not None:
            return cached

    payout_data = calculate_commission_payout_analytics(filters)
    loss_data = calculate_revenue_loss_analytics(filters)
    
    result = {
        'payout_analytics': payout_data,
        'loss_analytics': loss_data,
    }
    if use_cache:
        cache.set(cache_key, result, CACHE_TTL)
    return result

def get_funnel_bi_data(filters=None, use_cache=True):
    cache_key = _generate_cache_key("funnel", filters)
    if use_cache:
        cached = cache.get(cache_key)
        if cached is not None:
            return cached

    result = calculate_funnel_analytics(filters)
    if use_cache:
        cache.set(cache_key, result, CACHE_TTL)
    return result

def get_demographic_bi_data(filters=None, use_cache=True):
    cache_key = _generate_cache_key("demographics", filters)
    if use_cache:
        cached = cache.get(cache_key)
        if cached is not None:
            return cached

    result = calculate_demographic_analytics(filters)
    if use_cache:
        cache.set(cache_key, result, CACHE_TTL)
    return result

def get_program_bi_data(filters=None, use_cache=True):
    cache_key = _generate_cache_key("programs", filters)
    if use_cache:
        cached = cache.get(cache_key)
        if cached is not None:
            return cached

    result = calculate_program_analytics(filters)
    if use_cache:
        cache.set(cache_key, result, CACHE_TTL)
    return result

def get_forecast_bi_data(filters=None, use_cache=True):
    cache_key = _generate_cache_key("forecast", filters)
    if use_cache:
        cached = cache.get(cache_key)
        if cached is not None:
            return cached

    result = calculate_predictive_forecasts(filters)
    if use_cache:
        cache.set(cache_key, result, CACHE_TTL)
    return result

def get_alert_bi_data(filters=None, use_cache=False): # Real-time alerts default
    cache_key = _generate_cache_key("alerts", filters)
    if use_cache:
        cached = cache.get(cache_key)
        if cached is not None:
            return cached

    result = calculate_stagnant_ticket_alerts(filters)
    if use_cache:
        cache.set(cache_key, result, 60)  # 1 min cache for alerts
    return result

def get_full_bi_dashboard_data(filters=None, use_cache=True):
    return {
        'financial': get_financial_bi_data(filters, use_cache),
        'funnel': get_funnel_bi_data(filters, use_cache),
        'demographics': get_demographic_bi_data(filters, use_cache),
        'programs': get_program_bi_data(filters, use_cache),
        'forecast': get_forecast_bi_data(filters, use_cache),
        'alerts': get_alert_bi_data(filters, use_cache=False),
    }
