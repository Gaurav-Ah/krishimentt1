from datetime import date, timedelta
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from .models import Equipment, Inquiry, Job, JobApplication, LabourEarning, LabourSkill, Notification


class JobApplicationAuthorizationTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.farmer = user_model.objects.create_user(
            username='test-farmer', email='farmer@example.test', password='test-pass-123',
            first_name='Farmer', phone='9000000001', role='farmer',
        )
        self.labour = user_model.objects.create_user(
            username='test-labour', email='labour@example.test', password='test-pass-123',
            first_name='Labour', phone='9000000002', role='labour',
        )
        self.labour.latitude = '19.000000'
        self.labour.longitude = '72.000000'
        self.labour.save(update_fields=['latitude', 'longitude'])
        start = date.today() + timedelta(days=1)
        self.job = Job.objects.create(
            farmer=self.farmer, title='Test harvest', description='Test job',
            category='harvesting', wage_per_day='500', duration_days=1,
            required_workers=1, start_date=start, end_date=start,
            address='Test location', latitude='19.000000', longitude='72.000000',
        )
        self.application = JobApplication.objects.create(job=self.job, labour=self.labour)
        self.client = APIClient()

    def test_farmer_cannot_apply_for_jobs_as_a_labour(self):
        self.client.force_authenticate(self.farmer)
        response = self.client.post('/api/job-applications/', {'job': self.job.id}, format='json')
        self.assertEqual(response.status_code, 403)
        self.assertEqual(JobApplication.objects.count(), 1)

    def test_nearby_labour_cannot_edit_or_delete_farmer_job(self):
        self.client.force_authenticate(self.labour)
        edit_response = self.client.patch(
            f'/api/jobs/{self.job.id}/', {'title': 'Changed by labour'}, format='json'
        )
        delete_response = self.client.delete(f'/api/jobs/{self.job.id}/')
        self.assertEqual(edit_response.status_code, 403)
        self.assertEqual(delete_response.status_code, 403)
        self.job.refresh_from_db()
        self.assertEqual(self.job.title, 'Test harvest')

    def test_labour_cannot_approve_own_pending_application(self):
        self.client.force_authenticate(self.labour)
        response = self.client.patch(
            f'/api/job-applications/{self.application.id}/', {'status': 'accepted'}, format='json'
        )
        self.assertEqual(response.status_code, 400)
        self.application.refresh_from_db()
        self.assertEqual(self.application.status, 'pending')

    def test_accepted_application_can_be_completed_and_earning_is_created(self):
        self.application.status = 'accepted'
        self.application.save()
        self.client.force_authenticate(self.labour)
        response = self.client.patch(
            f'/api/job-applications/{self.application.id}/', {'status': 'completed'}, format='json'
        )
        self.assertEqual(response.status_code, 200)
        self.application.refresh_from_db()
        self.assertEqual(self.application.status, 'completed')
        self.assertTrue(LabourEarning.objects.filter(job_application=self.application).exists())


class LoginIdentifierTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username='login-test-user', email='login-test@example.test',
            password='Login-Test-Password-82!', first_name='Login Test',
            phone='9000000003', role='farmer',
        )
        self.client = APIClient()

    def test_login_accepts_username(self):
        response = self.client.post('/api/auth/login/', {
            'username': self.user.username, 'password': 'Login-Test-Password-82!',
        }, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['user']['id'], self.user.id)

    def test_login_accepts_email_case_insensitively(self):
        response = self.client.post('/api/auth/login/', {
            'username': 'LOGIN-TEST@EXAMPLE.TEST', 'password': 'Login-Test-Password-82!',
        }, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['user']['id'], self.user.id)

    def test_login_rejects_wrong_password(self):
        response = self.client.post('/api/auth/login/', {
            'username': self.user.username, 'password': 'incorrect-password',
        }, format='json')
        self.assertEqual(response.status_code, 401)

    def test_token_refresh_returns_new_access_token(self):
        login_res = self.client.post('/api/auth/login/', {
            'username': self.user.username, 'password': 'Login-Test-Password-82!',
        }, format='json')
        refresh_token = login_res.data['refresh']
        refresh_res = self.client.post('/api/auth/refresh/', {'refresh': refresh_token}, format='json')
        self.assertEqual(refresh_res.status_code, 200)
        self.assertIn('access', refresh_res.data)


class EquipmentAndInquirySecurityTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.seller = user_model.objects.create_user(
            username='seller-1', email='seller1@example.test', password='Password-123!',
            first_name='Seller', phone='9000000010', role='farmer',
        )
        self.other_user = user_model.objects.create_user(
            username='other-1', email='other1@example.test', password='Password-123!',
            first_name='Other', phone='9000000011', role='farmer',
        )
        self.equipment = Equipment.objects.create(
            title='Tractor 50HP',
            description='Well maintained tractor',
            price='450000.00',
            category='Tractors',
            condition='Used - Good',
            location='Pune',
            seller=self.seller,
        )
        self.client = APIClient()

    def test_equipment_categories_and_conditions_accessible(self):
        cat_res = self.client.get('/api/equipment/categories/')
        cond_res = self.client.get('/api/equipment/conditions/')
        self.assertEqual(cat_res.status_code, 200)
        self.assertIn('categories', cat_res.data)
        self.assertEqual(cond_res.status_code, 200)
        self.assertIn('conditions', cond_res.data)

    def test_non_seller_cannot_modify_or_delete_equipment(self):
        self.client.force_authenticate(self.other_user)
        patch_res = self.client.patch(
            f'/api/equipment/{self.equipment.id}/', {'price': '1.00'}, format='json'
        )
        del_res = self.client.delete(f'/api/equipment/{self.equipment.id}/')
        self.assertEqual(patch_res.status_code, 403)
        self.assertEqual(del_res.status_code, 403)

    @override_settings(RESEND_API_KEY='')
    def test_buy_equipment_validates_email_and_creates_inquiry_and_notification(self):
        bad_res = self.client.post('/api/buy-equipment/', {
            'equipment_id': self.equipment.id,
            'buyer_name': 'Buyer',
            'buyer_email': 'not-an-email',
            'message': 'Interested',
        }, format='json')
        self.assertEqual(bad_res.status_code, 400)

        ok_res = self.client.post('/api/buy-equipment/', {
            'equipment_id': self.equipment.id,
            'buyer_name': 'Buyer',
            'buyer_email': 'buyer@example.test',
            'buyer_phone': '9876543210',
            'message': 'Please call me',
        }, format='json')
        self.assertEqual(ok_res.status_code, 200)
        self.assertEqual(Inquiry.objects.filter(seller=self.seller).count(), 1)
        self.assertEqual(Notification.objects.filter(user=self.seller).count(), 1)

    def test_other_user_cannot_read_seller_inquiries(self):
        Inquiry.objects.create(
            equipment=self.equipment,
            seller=self.seller,
            buyer_name='Buyer',
            buyer_email='buyer@example.test',
            message='Hi',
        )
        self.client.force_authenticate(self.other_user)
        res = self.client.get('/api/inquiries/')
        self.assertEqual(res.status_code, 200)
        self.assertEqual(len(res.data), 0)

    @override_settings(RESEND_API_KEY='re_test_mock_key', RESEND_FROM_EMAIL='KrishiMent <onboarding@resend.dev>')
    @patch('resend.Emails.send')
    def test_buy_equipment_sends_escaped_html_and_reply_to_via_resend(self, mock_resend_send):
        mock_resend_send.return_value = {'id': 'email_123'}
        res = self.client.post('/api/buy-equipment/', {
            'equipment_id': self.equipment.id,
            'buyer_name': '<script>alert(1)</script>',
            'buyer_email': 'buyer@example.test',
            'buyer_phone': '9876543210',
            'message': 'Interested <b>now</b>',
        }, format='json')
        self.assertEqual(res.status_code, 200)
        self.assertTrue(res.data['email_sent'])
        self.assertEqual(Notification.objects.filter(user=self.seller).count(), 1)
        mock_resend_send.assert_called_once()
        payload = mock_resend_send.call_args[0][0]
        self.assertEqual(payload['to'], [self.seller.email])
        self.assertEqual(payload['reply_to'], 'buyer@example.test')
        self.assertIn('&lt;script&gt;alert(1)&lt;/script&gt;', payload['html'])
        self.assertNotIn('<script>', payload['html'])

    @override_settings(RESEND_API_KEY='re_test_mock_key', RESEND_FROM_EMAIL='KrishiMent <onboarding@resend.dev>')
    @patch('resend.Emails.send', side_effect=RuntimeError('Resend test-mode restriction'))
    def test_buy_equipment_preserves_notification_when_resend_fails(self, mock_resend_send):
        res = self.client.post('/api/buy-equipment/', {
            'equipment_id': self.equipment.id,
            'buyer_name': 'Buyer',
            'buyer_email': 'buyer@example.test',
            'message': 'Hello',
        }, format='json')
        self.assertEqual(res.status_code, 200)
        self.assertFalse(res.data['email_sent'])
        self.assertEqual(Inquiry.objects.filter(seller=self.seller).count(), 1)
        self.assertEqual(Notification.objects.filter(user=self.seller).count(), 1)
        mock_resend_send.assert_called_once()


class HealthSkillsAndEarningsTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.farmer = user_model.objects.create_user(
            username='farmer-h', email='farmerh@example.test', password='Password-123!',
            first_name='FarmerH', phone='9000000020', role='farmer',
        )
        self.labour = user_model.objects.create_user(
            username='labour-h', email='labourh@example.test', password='Password-123!',
            first_name='LabourH', phone='9000000021', role='labour',
        )
        self.client = APIClient()

    def test_health_endpoint_returns_ok(self):
        res = self.client.get('/api/health/')
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data['status'], 'ok')

    def test_labour_can_create_and_list_skills(self):
        self.client.force_authenticate(self.labour)
        res = self.client.post('/api/labour-skills/', {
            'skill_name': 'Tractor Driving',
            'category': 'machinery',
            'experience_level': 'advanced',
            'years_of_experience': 4,
        }, format='json')
        self.assertEqual(res.status_code, 201)
        self.assertEqual(LabourSkill.objects.filter(labour=self.labour).count(), 1)

    def test_create_earning_from_completed_job_endpoint(self):
        start = date.today()
        end = start + timedelta(days=2)
        job = Job.objects.create(
            farmer=self.farmer, title='Sowing', description='Sowing wheat',
            category='planting', wage_per_day='600', duration_days=3,
            required_workers=1, start_date=start, end_date=end,
            address='Nashik', latitude='19.997500', longitude='73.789800',
        )
        app = JobApplication.objects.create(job=job, labour=self.labour, status='completed')
        self.client.force_authenticate(self.labour)
        res = self.client.post('/api/labour-earnings/create_from_job/', {
            'job_application_id': app.id,
        }, format='json')
        self.assertEqual(res.status_code, 201)
        self.assertEqual(float(res.data['total_amount']), 1800.0)
