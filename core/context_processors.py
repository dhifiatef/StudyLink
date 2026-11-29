from django.conf import settings

def global_settings(request):
    return {
        'BRAND_NAME': getattr(settings, 'BRAND_NAME', 'Study Link Agency'),
        'BRAND_SUBTITLE': getattr(settings, 'BRAND_SUBTITLE', 'STUDY LINK AGENCY SDN. BHD.'),
        'DEFAULT_CURRENCY': getattr(settings, 'DEFAULT_CURRENCY', 'USD'),
    }
