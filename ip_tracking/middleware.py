import logging
from django.http import HttpResponseForbidden
from django.core.cache import cache
from django.utils import timezone
from ipware import get_client_ip
from .models import RequestLog, BlockedIP

logger = logging.getLogger(__name__)

class IPLoggingMiddleware:
    """Middleware for IP logging and blacklisting (Task 0, 1, 2)"""
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Get client IP
        client_ip, is_routable = get_client_ip(request)
        
        if client_ip is None:
            # Unable to get the client's IP address
            client_ip = '0.0.0.0'
        
        # Check if IP is blacklisted (Task 1)
        if self._is_ip_blocked(client_ip):
            logger.warning(f"Blocked request from blacklisted IP: {client_ip}")
            return HttpResponseForbidden("Access denied. Your IP has been blocked.")
        
        # Process the request
        response = self.get_response(request)
        
        # Log the request (Task 0 & Task 2)
        self._log_request(client_ip, request, response)
        
        return response
    
    def _is_ip_blocked(self, ip_address):
        """Check if IP is in blacklist with caching"""
        cache_key = f"blocked_ip_{ip_address}"
        is_blocked = cache.get(cache_key)
        
        if is_blocked is None:
            is_blocked = BlockedIP.objects.filter(
                ip_address=ip_address,
                is_active=True
            ).exists()
            # Cache for 5 minutes
            cache.set(cache_key, is_blocked, 300)
        
        return is_blocked
    
    def _log_request(self, ip_address, request, response):
        """Log request details with optional geolocation (Task 0 & Task 2)"""
        try:
            # Get geolocation from cache or service
            country, city = self._get_geolocation(ip_address)
            
            # Log the request
            RequestLog.objects.create(
                ip_address=ip_address,
                path=request.path,
                country=country,
                city=city,
                user_agent=request.META.get('HTTP_USER_AGENT', '')
            )
            
        except Exception as e:
            logger.error(f"Error logging request: {e}")
    
    def _get_geolocation(self, ip_address):
        """Get geolocation data with caching (Task 2)"""
        if ip_address in ['127.0.0.1', 'localhost', '0.0.0.0']:
            return None, None
        
        cache_key = f"geo_{ip_address}"
        geolocation_data = cache.get(cache_key)
        
        if geolocation_data is None:
            try:
                # Using django-ipgeolocation
                from ipgeolocation import Geolocation
                geo = Geolocation()
                location = geo.get_location(ip=ip_address)
                
                if location and hasattr(location, 'country') and hasattr(location, 'city'):
                    geolocation_data = (location.country, location.city)
                else:
                    geolocation_data = (None, None)
                
                # Cache for 24 hours (86400 seconds)
                cache.set(cache_key, geolocation_data, 86400)
                
            except Exception as e:
                logger.warning(f"Could not get geolocation for {ip_address}: {e}")
                geolocation_data = (None, None)
                # Cache failures for 1 hour
                cache.set(cache_key, geolocation_data, 3600)
        
        return geolocation_data