"""
Management command: python manage.py seed_data

Creates:
  - A superuser  (admin / admin123)
  - 6 sample courses
  - 20 sample students spread across those courses
"""

import random
from datetime import date, timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from students.models import Course, Student


COURSES = [
    {
        'title': 'Computer Science',
        'description': 'Foundations of algorithms, data structures, and software engineering.',
        'credits': 120,
    },
    {
        'title': 'Data Science',
        'description': 'Statistics, machine learning, and data visualisation.',
        'credits': 90,
    },
    {
        'title': 'Web Development',
        'description': 'Full-stack web development with modern frameworks.',
        'credits': 60,
    },
    {
        'title': 'Cybersecurity',
        'description': 'Network security, cryptography, and ethical hacking.',
        'credits': 80,
    },
    {
        'title': 'Artificial Intelligence',
        'description': 'Neural networks, NLP, and computer vision.',
        'credits': 100,
    },
    {
        'title': 'Cloud Computing',
        'description': 'AWS, Azure, GCP, and cloud-native architecture.',
        'credits': 70,
    },
]

STUDENTS = [
    ('Alice Johnson', 'alice.johnson@example.com'),
    ('Bob Smith', 'bob.smith@example.com'),
    ('Carol Williams', 'carol.williams@example.com'),
    ('David Brown', 'david.brown@example.com'),
    ('Emma Davis', 'emma.davis@example.com'),
    ('Frank Miller', 'frank.miller@example.com'),
    ('Grace Wilson', 'grace.wilson@example.com'),
    ('Henry Moore', 'henry.moore@example.com'),
    ('Isabelle Taylor', 'isabelle.taylor@example.com'),
    ('Jack Anderson', 'jack.anderson@example.com'),
    ('Karen Thomas', 'karen.thomas@example.com'),
    ('Liam Jackson', 'liam.jackson@example.com'),
    ('Mia White', 'mia.white@example.com'),
    ('Noah Harris', 'noah.harris@example.com'),
    ('Olivia Martin', 'olivia.martin@example.com'),
    ('Patrick Garcia', 'patrick.garcia@example.com'),
    ('Quinn Martinez', 'quinn.martinez@example.com'),
    ('Rachel Robinson', 'rachel.robinson@example.com'),
    ('Samuel Clark', 'samuel.clark@example.com'),
    ('Tina Rodriguez', 'tina.rodriguez@example.com'),
]


def random_date(start_year=2020, end_year=2025):
    start = date(start_year, 1, 1)
    end = date(end_year, 12, 31)
    delta = end - start
    return start + timedelta(days=random.randint(0, delta.days))


class Command(BaseCommand):
    help = 'Seed the database with sample courses and students.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing data before seeding.',
        )

    def handle(self, *args, **options):
        if options['clear']:
            Student.objects.all().delete()
            Course.objects.all().delete()
            self.stdout.write(self.style.WARNING('Cleared existing data.'))

        # Superuser
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
            self.stdout.write(self.style.SUCCESS('Created superuser: admin / admin123'))
        else:
            self.stdout.write('Superuser "admin" already exists — skipping.')

        # Courses
        courses = []
        for data in COURSES:
            obj, created = Course.objects.get_or_create(
                title=data['title'],
                defaults={'description': data['description'], 'credits': data['credits']},
            )
            courses.append(obj)
            status = 'Created' if created else 'Exists'
            self.stdout.write(f'  {status}: Course "{obj.title}"')

        # Students
        for name, email in STUDENTS:
            course = random.choice(courses)
            obj, created = Student.objects.get_or_create(
                email=email,
                defaults={
                    'name': name,
                    'course': course,
                    'enrollment_date': random_date(),
                },
            )
            status = 'Created' if created else 'Exists'
            self.stdout.write(f'  {status}: Student "{obj.name}"')

        self.stdout.write(self.style.SUCCESS('\nSeed complete!'))
        self.stdout.write('  Courses : %d' % Course.objects.count())
        self.stdout.write('  Students: %d' % Student.objects.count())
        self.stdout.write('\nLogin at /login/ with  admin / admin123')
