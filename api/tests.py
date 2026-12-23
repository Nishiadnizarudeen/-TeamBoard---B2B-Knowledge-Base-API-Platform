from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework.test import APITestCase

from .models import KBEntry, QueryLog


class TeamBoardAPITestCase(APITestCase):
    def register(self, username='acmecorp'):
        response = self.client.post(
            reverse('register'),
            {
                'username': username,
                'password': 'securepass123',
                'company_name': 'Acme Corp',
                'email': f'{username}@example.com',
            },
            format='json',
        )
        self.assertEqual(response.status_code, 201)
        return response.data

    def auth(self, token):
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

    def test_register_login_query_and_summary(self):
        registered = self.register()
        self.auth(registered['access'])

        KBEntry.objects.create(
            question='What is select_related?',
            answer='It performs SQL joins.',
            category=KBEntry.Category.DATABASE,
        )
        response = self.client.post(
            reverse('kb-query'),
            {'search': 'select_related'},
            format='json',
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(QueryLog.objects.count(), 1)

        user = User.objects.get(username='acmecorp')
        user.company.role = user.company.Role.ADMIN
        user.company.save(update_fields=['role'])
        summary = self.client.get(reverse('usage-summary'))
        self.assertEqual(summary.status_code, 200)
        self.assertEqual(summary.data['total_queries'], 1)
        self.assertEqual(summary.data['active_companies'], 1)

    def test_duplicate_register_and_blank_query(self):
        registered = self.register()
        duplicate = self.client.post(
            reverse('register'),
            {
                'username': 'acmecorp',
                'password': 'securepass123',
                'company_name': 'Acme Corp',
            },
            format='json',
        )
        self.assertEqual(duplicate.status_code, 400)

        self.auth(registered['access'])
        blank = self.client.post(
            reverse('kb-query'),
            {'search': '   '},
            format='json',
        )
        self.assertEqual(blank.status_code, 400)
        self.assertEqual(QueryLog.objects.count(), 0)

    def test_client_cannot_access_usage_summary(self):
        registered = self.register()
        self.auth(registered['access'])
        response = self.client.get(reverse('usage-summary'))
        self.assertEqual(response.status_code, 403)

    def test_swagger_ui_and_openapi_schema_are_public(self):
        self.client.credentials()
        docs = self.client.get(reverse('swagger-ui'))
        schema = self.client.get(reverse('schema'))
        self.assertEqual(docs.status_code, 200)
        self.assertEqual(schema.status_code, 200)
        self.assertIn('openapi', schema.data)
