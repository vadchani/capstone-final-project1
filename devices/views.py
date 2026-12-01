from django.db.models import Count, Q
from django.shortcuts import render

from .models import Device


def dashboard(request):
	totals = Device.objects.aggregate(
		total=Count("pk"), online=Count("pk", filter=Q(status=Device.Status.ONLINE)),
		offline=Count("pk", filter=Q(status=Device.Status.OFFLINE)),
		locations=Count("location", distinct=True),
	)
	sites = Device.objects.values("location").annotate(
		total=Count("pk"), offline=Count("pk", filter=Q(status=Device.Status.OFFLINE))
	).order_by("location")
	return render(request, "devices/dashboard.html", {"totals": totals, "sites": sites})


def inventory(request):
	devices = Device.objects.order_by("device_id")
	query = request.GET.get("q", "").strip()
	kind = request.GET.get("device_type", "")
	status = request.GET.get("status", "")
	if query:
		devices = devices.filter(Q(device_id__icontains=query) | Q(device_name__icontains=query)
								 | Q(ip_address__icontains=query) | Q(location__icontains=query))
	if kind in Device.Type.values:
		devices = devices.filter(device_type=kind)
	if status in Device.Status.values:
		devices = devices.filter(status=status)
	return render(request, "devices/device_list.html", {
		"devices": devices, "query": query, "kind": kind, "status": status,
		"types": Device.Type.values, "statuses": Device.Status.values,
	})
