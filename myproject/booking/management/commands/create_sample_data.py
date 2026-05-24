from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from booking.models import Turf


class Command(BaseCommand):
    help = 'Create sample turfs and a demo user'

    def handle(self, *args, **options):
        User = get_user_model()
        if not User.objects.filter(username='demo').exists():
            User.objects.create_user('demo', 'demo@example.com', 'demopass')
            self.stdout.write(self.style.SUCCESS('Created demo user (demo/demopass)'))

        samples = [
            {
                'name': 'Central Arena',
                'location': 'Downtown',
                'sports': 'Football, Futsal',
                'description': 'Premium turf with floodlights and seating.',
                'price_per_hour': '40.00',
                'cover_image': 'https://images.unsplash.com/photo-1517649763962-0c623066013b?auto=format&fit=crop&w=800&q=80'
            },
            {
                'name': 'Riverside Sports Hub',
                'location': 'Riverside',
                'sports': 'Football, Cricket',
                'description': 'Scenic venue with modern facilities.',
                'price_per_hour': '30.00',
                'cover_image': 'https://images.unsplash.com/photo-1505842465776-3d5a6d494707?auto=format&fit=crop&w=900&q=80'
            }
        ]

        created = 0
        for s in samples:
            if not Turf.objects.filter(name=s['name']).exists():
                Turf.objects.create(
                    name=s['name'],
                    location=s['location'],
                    sports=s['sports'],
                    description=s['description'],
                    price_per_hour=s['price_per_hour'],
                    cover_image=s['cover_image']
                )
                created += 1

        if created:
            self.stdout.write(self.style.SUCCESS(f'Created {created} sample turfs'))
        else:
            self.stdout.write('Sample turfs already exist')