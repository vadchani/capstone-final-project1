from django.core.management.base import BaseCommand
from django.db import transaction

from devices.models import Device


class Command(BaseCommand):
    help = "Add the 15 NetPulse lab devices without modifying existing records."

    @transaction.atomic
    def handle(self, *args, **options):
        sites = (("Chennai", "MAA"), ("Bengaluru", "BLR"), ("Hyderabad", "HYD"),
                 ("Coimbatore", "CJB"), ("Mumbai", "BOM"))
        roles = ((Device.Type.ROUTER, "RTR", "Gateway"), (Device.Type.SWITCH, "SW", "Access"),
                 (Device.Type.SERVER, "SRV", "Compute"))
        offline = {"MAA-SW", "HYD-RTR", "CJB-SRV", "BOM-SRV"}
        created_count = 0
        for subnet, (location, site) in enumerate(sites, 1):
            for host, (kind, code, name) in enumerate(roles, 1):
                device_id = f"{site}-{code}"
                _, created = Device.objects.get_or_create(device_id=device_id, defaults={
                    "device_name": f"{location} {name}", "device_type": kind,
                    "ip_address": f"10.24.{subnet}.{host}", "location": location,
                    "status": Device.Status.OFFLINE if device_id in offline else Device.Status.ONLINE,
                })
                created_count += int(created)
        self.stdout.write(f"Created: {created_count}; existing: {len(sites)*len(roles)-created_count}; "
                          f"current total: {Device.objects.count()}")