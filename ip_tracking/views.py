from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django_ratelimit.decorators import ratelimit
from django.core.cache import cache
from django.http import JsonResponse
from .models import RequestLog, BlockedIP, SuspiciousIP

@ratelimit(key='ip', rate='10/m', method='POST', block=True)
@ratelimit(key='ip', rate='5/m', method='POST', block=True)
def sensitive_login_view(request):
    """
    Example sensitive view with rate limiting (Task 3)
    Anonymous: 5 requests/minute
    Authenticated: 10 requests/minute
    """
    if request.method == 'POST':
        # Your authentication logic here
        # ...
        return JsonResponse({'status': 'login_attempt_logged'})
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)

@login_required
@user_passes_test(lambda u: u.is_staff)
def ip_analytics_dashboard(request):
    """Dashboard for viewing IP analytics"""
    recent_logs = RequestLog.objects.all().order_by('-timestamp')[:100]
    blocked_ips = BlockedIP.objects.filter(is_active=True)
    suspicious_ips = SuspiciousIP.objects.all().order_by('-last_detected')
    
    # Basic analytics
    total_requests = RequestLog.objects.count()
    unique_ips = RequestLog.objects.values('ip_address').distinct().count()
    
    context = {
        'recent_logs': recent_logs,
        'blocked_ips': blocked_ips,
        'suspicious_ips': suspicious_ips,
        'total_requests': total_requests,
        'unique_ips': unique_ips,
    }
    
    return render(request, 'ip_tracking/dashboard.html', context)

@ratelimit(key='ip', rate='60/m')
def api_endpoint(request):
    """Example API endpoint with rate limiting"""
    return JsonResponse({'message': 'API response'})

# Rate limited registration view
@ratelimit(key='ip', rate='3/h')  # 3 registrations per hour per IP
def register_view(request):
    """Registration view with rate limiting"""
    if request.method == 'POST':
        # Registration logic
        pass
    return JsonResponse({'status': 'registration_view'})