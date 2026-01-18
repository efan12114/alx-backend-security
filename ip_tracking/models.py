from django.db import models
from django.utils import timezone

class RequestLog(models.Model):
    """Model for storing IP request logs (Task 0 & Task 2)"""
    ip_address = models.GenericIPAddressField()
    timestamp = models.DateTimeField(auto_now_add=True)
    path = models.CharField(max_length=500)
    country = models.CharField(max_length=100, blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)
    user_agent = models.TextField(blank=True, null=True)
    
    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['ip_address', 'timestamp']),
            models.Index(fields=['timestamp']),
        ]
    
    def __str__(self):
        return f"{self.ip_address} - {self.path} - {self.timestamp}"

class BlockedIP(models.Model):
    """Model for blacklisted IPs (Task 1)"""
    ip_address = models.GenericIPAddressField(unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    reason = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = "Blocked IP"
        verbose_name_plural = "Blocked IPs"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.ip_address} - {self.created_at}"

class SuspiciousIP(models.Model):
    """Model for storing suspicious IPs detected by anomaly detection (Task 4)"""
    ip_address = models.GenericIPAddressField(unique=True)
    reason = models.TextField()
    request_count = models.IntegerField(default=0)
    first_detected = models.DateTimeField(auto_now_add=True)
    last_detected = models.DateTimeField(auto_now=True)
    is_verified = models.BooleanField(default=False)
    
    class Meta:
        verbose_name = "Suspicious IP"
        verbose_name_plural = "Suspicious IPs"
        ordering = ['-last_detected']
    
    def __str__(self):
        return f"{self.ip_address} - {self.reason[:50]}"