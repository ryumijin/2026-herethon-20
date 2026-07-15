from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Class, Sport


class ClassViewTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            email='host@example.com', nickname='개설자', password='password123',
            is_verified_athlete=True,
        )
        self.sport = Sport.objects.create(name='러닝')
        self.class_obj = Class.objects.create(
            host=self.user, sport=self.sport, title='러닝 클래스',
            description='소개', curriculum='과정', level='초급', target='누구나',
            price=10000, location='서울', capacity=10, status=Class.Status.OPEN,
        )

    def test_class_list_renders_html(self):
        response = self.client.get(reverse('class-list'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'classes/class_list.html')
        self.assertContains(response, self.class_obj.title)

    def test_class_detail_renders_html(self):
        response = self.client.get(reverse('class-detail', args=[self.class_obj.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'classes/class_detail.html')

    def test_my_classes_requires_login(self):
        response = self.client.get(reverse('class-mine'))
        self.assertEqual(response.status_code, 302)
