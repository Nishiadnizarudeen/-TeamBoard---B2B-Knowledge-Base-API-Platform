from django.core.management.base import BaseCommand

from api.models import KBEntry


class Command(BaseCommand):
    help = 'Seed the knowledge base with example Q&A entries'

    def handle(self, *args, **options):
        entries = [
            {
                'question': 'What is select_related in Django ORM?',
                'answer': 'select_related performs a SQL JOIN and fetches related objects efficiently.',
                'category': 'database',
            },
            {
                'question': 'How do I use transaction.atomic in Django?',
                'answer': 'Wrap database operations in transaction.atomic so they commit or roll back together.',
                'category': 'framework',
            },
            {
                'question': 'How do JWT access tokens work?',
                'answer': 'A JWT access token carries signed claims and is sent in the Authorization bearer header.',
                'category': 'api',
            },
            {
                'question': 'How do I create PostgreSQL indexes?',
                'answer': 'Create indexes on frequently filtered columns to improve query performance.',
                'category': 'database',
            },
            {
                'question': 'What is Docker Compose?',
                'answer': 'Docker Compose defines and runs multiple containers from a single configuration file.',
                'category': 'cloud',
            },
        ]
        created = 0
        for entry in entries:
            _, was_created = KBEntry.objects.get_or_create(
                question=entry['question'],
                defaults={
                    'answer': entry['answer'],
                    'category': entry['category'],
                },
            )
            created += was_created
        self.stdout.write(self.style.SUCCESS(f'Seeded {created} knowledge base entries'))
