from django.contrib import admin
from django.db import IntegrityError, transaction
from django.test import TestCase

from .models import Device

class DeviceTests(TestCase):
	def test_defaults_identity_and_registration(self):
		fields = dict(device_id="LAB-1", device_name="Core", device_type="Router",
					  ip_address="10.1.1.1", location="Chennai")
		device = Device.objects.create(**fields)
		self.assertEqual(device.status, "Online")
		self.assertIsNotNone(device.created_at)
		self.assertEqual(str(device), "LAB-1 - Core")
		self.assertTrue(admin.site.is_registered(Device))
		with self.assertRaises(IntegrityError), transaction.atomic():
			Device.objects.create(**fields)


class PageTests(TestCase):
	def test_empty_pages(self):
		self.assertEqual(self.client.get('/').context['totals'],
						 dict(total=0, online=0, offline=0, locations=0))
		self.assertContains(self.client.get('/devices/'), 'No matching devices.')

	def test_counts_search_and_filters(self):
		from django.urls import reverse
		for number, (kind, status) in enumerate([('Router', 'Online'), ('Switch', 'Offline')], 1):
			Device.objects.create(device_id=f'LAB-{number}', device_name=f'Core {number}',
								  device_type=kind, status=status, location='Pune', ip_address=f'10.0.0.{number}')
		self.assertEqual(self.client.get('/').context['totals'], dict(total=2, online=1, offline=1, locations=1))
		for query in ('lab-', 'cOrE', '10.0.', 'pune'):
			response = self.client.get('/devices/', {'q': query, 'status': 'Offline', 'device_type': 'Switch'})
			self.assertContains(response, 'LAB-2')
			self.assertNotContains(response, 'LAB-1')
		self.assertContains(response, reverse('admin:devices_device_add'))
		self.assertContains(self.client.get('/devices/', {'device_type': 'Server'}), 'No matching devices.')
		self.assertContains(self.client.get('/devices/', {'status': 'Online'}), 'LAB-1')


class SeedTests(TestCase):
	def seed(self):
		from io import StringIO
		from django.core.management import call_command
		output = StringIO()
		call_command('seed_devices', stdout=output)
		return output.getvalue().strip()

	def test_seed_twice_and_dashboard(self):
		self.assertEqual(self.seed(), 'Created: 15; existing: 0; current total: 15')
		self.assertEqual(self.seed(), 'Created: 0; existing: 15; current total: 15')
		self.assertEqual(self.client.get('/').context['totals'], dict(total=15, online=11, offline=4, locations=5))
		for kind in Device.Type.values:
			self.assertEqual(self.client.get('/devices/', {'device_type': kind}).context['devices'].count(), 5)
		offline = self.client.get('/devices/', {'status': 'Offline'}).context['devices']
		self.assertEqual(offline.count(), 4)

	def test_existing_records_preserved(self):
		for device_id in ('MAA-SW', 'LEARNER'):
			Device.objects.create(device_id=device_id, device_name='My custom device', device_type='Server',
								  ip_address='192.168.10.8', location='Pune')
		before = list(Device.objects.values().order_by('pk'))
		self.assertEqual(self.seed(), 'Created: 14; existing: 1; current total: 16')
		self.assertEqual(list(Device.objects.filter(device_id__in=['MAA-SW', 'LEARNER']).values().order_by('pk')), before)

	def test_admin_search_filter_and_add(self):
		from django.contrib.auth import get_user_model
		from django.urls import reverse
		self.seed()
		staff = get_user_model().objects.create(username='test-staff', is_staff=True, is_superuser=True)
		self.client.force_login(staff)
		self.assertContains(self.client.get(reverse('admin:index')), reverse('admin:devices_device_add'))
		self.assertContains(self.client.get(reverse('admin:devices_device_add')), 'name="device_id"')
		response = self.client.get(reverse('admin:devices_device_changelist'),
								   {'q': 'Chennai', 'status__exact': 'Offline', 'device_type__exact': 'Switch'})
		self.assertEqual(list(response.context['cl'].queryset.values_list('device_id', flat=True)), ['MAA-SW'])
