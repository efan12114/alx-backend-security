from django.contrib import admin
from .models import RequestLog, BlockedIP, SuspiciousIP

@admin.register(RequestLog)
class RequestLogAdmin(admin.ModelAdmin):
    list_display = ('ip_address', 'path', 'country', 'city', 'timestamp')
    list_filter = ('country', 'timestamp', 'path')
    search_fields = ('ip_address', 'path')
    readonly_fields = ('timestamp',)
    date_hierarchy = 'timestamp'

@admin.register(BlockedIP)
class BlockedIPAdmin(admin.ModelAdmin):
    list_display = ('ip_address', 'reason', 'created_at', 'is_active')
    list_filter = ('is_active', 'created_at')
    search_fields = ('ip_address', 'reason')
    actions = ['activate_block', 'deactivate_block']
    
    def activate_block(self, request, queryset):
        queryset.update(is_active=True)
    activate_block.short_description = "Activate selected blocks"
    
    def deactivate_block(self, request, queryset):
        queryset.update(is_active=False)
    deactivate_block.short_description = "Deactivate selected blocks"

@admin.register(SuspiciousIP)
class SuspiciousIPAdmin(admin.ModelAdmin):
    list_display = ('ip_address', 'reason', 'request_count', 'first_detected', 'last_detected', 'is_verified')
    list_filter = ('is_verified', 'first_detected')
    search_fields = ('ip_address', 'reason')
    readonly_fields = ('first_detected', 'last_detected')
    actions = ['mark_verified', 'add_to_blocklist']
    
    def mark_verified(self, request, queryset):
        queryset.update(is_verified=True)
    mark_verified.short_description = "Mark selected as verified"
    
    def add_to_blocklist(self, request, queryset):
        for suspicious_ip in queryset:
            BlockedIP.objects.get_or_create(
                ip_address=suspicious_ip.ip_address,
                defaults={'reason': f'Auto-blocked: {suspicious_ip.reason}'}
            )
    add_to_blocklist.short_description = "Add selected IPs to blocklist"