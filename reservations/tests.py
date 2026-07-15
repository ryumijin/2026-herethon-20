from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from classes.models import Class, ClassSchedule, Sport
from .models import Reservation


class ReservationViewTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.host = User.objects.create_user(email='host@example.com', nickname='호스트', password='password123')
        self.user = User.objects.create_user(email='user@example.com', nickname='회원', password='password123')
        sport = Sport.objects.create(name='테니스')
        self.class_obj = Class.objects.create(
            host=self.host, sport=sport, title='테니스 클래스', description='소개',
            curriculum='과정', level='초급', target='누구나', price=10000,
            location='서울', capacity=10, status=Class.Status.OPEN,
        )

    def test_reservation_list_requires_login(self):
        # 비회원이 접근했을 때 로그인 주소로 올바르게 튕겨 나가는지 완벽 검증
        response = self.client.get(reverse('reservation-list'))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('reservation-list')}")

    def test_logged_in_reservation_list_renders_html(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse('reservation-list'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'reservations/reservation_list.html')
        self.assertNotIn('application/json', response.headers.get('Content-Type', ''))