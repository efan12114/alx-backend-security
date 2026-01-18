from celery import shared_task
from django.utils import timezone
from datetime import timedelta
from django.db.models import Count, Q
from .models import RequestLog, SuspiciousIP

@shared_task
def detect_suspicious_activity():
    """
    Celery task to detect suspicious IP activity (Task 4)
    Runs hourly to flag IPs exceeding thresholds
    """
    one_hour_ago = timezone.now() - timedelta(hours=1)
    
    # Detect IPs with high request volume (>100 requests/hour)
    high_volume_ips = RequestLog.objects.filter(
        timestamp__gte=one_hour_ago
    ).values('ip_address').annotate(
        request_count=Count('id')
    ).filter(
        request_count__gt=100
    )
    
    for ip_data in high_volume_ips:
        ip_address = ip_data['ip_address']
        count = ip_data['request_count']
        
        SuspiciousIP.objects.update_or_create(
            ip_address=ip_address,
            defaults={
                'reason': f'High request volume: {count} requests in the last hour',
                'request_count': count
            }
        )
    
    # Detect access to sensitive paths
    sensitive_paths = ['/admin', '/login', '/api/auth', '/api/token']
    sensitive_access = RequestLog.objects.filter(
        timestamp__gte=one_hour_ago,
        path__in=sensitive_paths
    ).values('ip_address').annotate(
        access_count=Count('id')
    ).filter(
        access_count__gt=10  # More than 10 accesses to sensitive paths
    )
    
    for ip_data in sensitive_access:
        ip_address = ip_data['ip_address']
        count = ip_data['access_count']
        
        SuspiciousIP.objects.update_or_create(
            ip_address=ip_address,
            defaults={
                'reason': f'Excessive access to sensitive paths: {count} attempts in the last hour',
                'request_count': count
            }
        )
    
    # Detect potential scanning behavior (accessing many different paths)
    scan_suspects = RequestLog.objects.filter(
        timestamp__gte=one_hour_ago
    ).values('ip_address').annotate(
        unique_paths=Count('path', distinct=True)
    ).filter(
        unique_paths__gt=50  # Accessed more than 50 unique paths
    )
    
    for ip_data in scan_suspects:
        ip_address = ip_data['ip_address']
        unique_paths = ip_data['unique_paths']
        
        SuspiciousIP.objects.update_or_create(
            ip_address=ip_address,
            defaults={
                'reason': f'Potential scanning behavior: accessed {unique_paths} unique paths in the last hour',
                'request_count': unique_paths
            }
        )
    
    return f"Anomaly detection completed. Found {len(high_volume_ips)} high-volume IPs."

@shared_task
def cleanup_old_logs():
    """Task to clean up old logs for privacy compliance"""
    retention_days = 30  # Keep logs for 30 days
    cutoff_date = timezone.now() - timedelta(days=retention_days)
    
    deleted_count, _ = RequestLog.objects.filter(
        timestamp__lt=cutoff_date
    ).delete()
    
    return f"Cleaned up {deleted_count} old log entries"