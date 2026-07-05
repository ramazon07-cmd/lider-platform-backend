from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.geography.models import District, Region
from apps.organizations.models import Organization
from apps.projects.models import Project, ProjectQuestion
from apps.rewards.models import Reward
from apps.subscriptions.models import SubscriptionPlan

User = get_user_model()


class Command(BaseCommand):
    help = 'Demo ma\'lumotlar: hududlar, admin, tashkilot, loyiha, premium va sovg\'alar.'

    def handle(self, *args, **options):
        regions = {
            'Toshkent shahri': ('TSH', ['Chilonzor tumani', 'Yunusobod tumani']),
            'Sirdaryo viloyati': ('SIR', ['Yangiyer shahri', 'Guliston shahri']),
            'Samarqand viloyati': ('SAM', ['Samarqand shahri']),
            'Farg\'ona viloyati': ('FER', ['Farg\'ona shahri']),
            'Andijon viloyati': ('AND', ['Andijon shahri']),
        }
        created_districts = {}
        for region_name, (code, district_names) in regions.items():
            region, _ = Region.objects.get_or_create(name=region_name, defaults={'code': code})
            for index, name in enumerate(district_names, start=1):
                district, _ = District.objects.get_or_create(
                    region=region,
                    name=name,
                    defaults={'code': f'{code}-{index:02d}'},
                )
                created_districts[name] = district

        admin, created = User.objects.get_or_create(
            email='admin@lider.uz',
            defaults={
                'first_name': 'Lider',
                'last_name': 'Admin',
                'is_staff': True,
                'is_superuser': True,
                'role': User.Role.ADMIN,
            },
        )
        if created:
            admin.set_password('Admin12345!')
            admin.save()

        organization, _ = Organization.objects.get_or_create(
            name='Lider Platformasi',
            defaults={
                'owner': admin,
                'description': 'Yoshlar uchun volontyorlik va liderlik platformasi.',
                'is_partner': True,
                'is_verified': True,
            },
        )

        now = timezone.now()
        district = created_districts['Yangiyer shahri']
        project, _ = Project.objects.get_or_create(
            title='Hududiy yoshlar volontyorligi',
            defaults={
                'organization': organization,
                'description': 'Yoshlar bilan hududiy volontyorlik tadbiri.',
                'application_deadline': now + timezone.timedelta(days=10),
                'event_start': now + timezone.timedelta(days=15),
                'event_end': now + timezone.timedelta(days=15, hours=4),
                'region': district.region,
                'district': district,
                'address': 'Yangiyer shahri',
                'volunteer_limit': 30,
                'points': 500,
                'status': Project.Status.PUBLISHED,
                'created_by': admin,
            },
        )
        ProjectQuestion.objects.get_or_create(
            project=project,
            text='Nega ushbu loyihada qatnashmoqchisiz?',
            defaults={'answer_type': ProjectQuestion.AnswerType.LONG_TEXT, 'order': 1},
        )

        SubscriptionPlan.objects.get_or_create(
            slug='premium-monthly',
            defaults={
                'name': 'Premium 30 kun',
                'price': 49000,
                'duration_days': 30,
                'points_multiplier': 1.50,
                'application_priority': 100,
                'benefits': ['Cheklanmagan ariza', '1.5x ball', 'Arizada ustunlik'],
            },
        )
        Reward.objects.get_or_create(name='Kitob', defaults={'required_points': 500, 'stock': 20})
        Reward.objects.get_or_create(name='Lider futbolkasi', defaults={'required_points': 1500, 'stock': 10})

        self.stdout.write(self.style.SUCCESS('Demo ma\'lumotlar tayyor.'))
        self.stdout.write('Admin: admin@lider.uz / Admin12345!')
