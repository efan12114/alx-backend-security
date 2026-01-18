from django.core.management.base import BaseCommand
from django.core.cache import cache
from ip_tracking.models import BlockedIP
import ipaddress

class Command(BaseCommand):
    help = 'Block an IP address by adding it to the BlockedIP model'
    
    def add_arguments(self, parser):
        parser.add_argument('ip_address', type=str, help='IP address to block')
        parser.add_argument(
            '--reason',
            type=str,
            default='Manual block',
            help='Reason for blocking the IP'
        )
    
    def handle(self, *args, **options):
        ip_address = options['ip_address']
        reason = options['reason']
        
        try:
            # Validate IP address
            ipaddress.ip_address(ip_address)
            
            # Check if already blocked
            blocked_ip, created = BlockedIP.objects.get_or_create(
                ip_address=ip_address,
                defaults={'reason': reason}
            )
            
            if created:
                # Clear cache for this IP
                cache.delete(f"blocked_ip_{ip_address}")
                self.stdout.write(
                    self.style.SUCCESS(f'Successfully blocked IP: {ip_address}')
                )
            else:
                blocked_ip.reason = reason
                blocked_ip.is_active = True
                blocked_ip.save()
                self.stdout.write(
                    self.style.WARNING(f'IP {ip_address} was already blocked. Updated reason.')
                )
            
            # Also clear the IP from suspicious IPs if exists
            from ip_tracking.models import SuspiciousIP
            SuspiciousIP.objects.filter(ip_address=ip_address).delete()
            
        except ValueError:
            self.stdout.write(
                self.style.ERROR(f'Invalid IP address: {ip_address}')
            )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error blocking IP: {e}')
            )