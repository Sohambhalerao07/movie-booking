from django.core.management.base import BaseCommand
from bookings.models import Movie, Show
from django.utils import timezone
from datetime import timedelta
import random

class Command(BaseCommand):
    help = 'Seeds the database with movies and shows'

    def handle(self, *args, **kwargs):
        self.stdout.write('Seeding data...')

        movies_data = [
            {'title': 'The Dark Knight', 'duration': 152, 'imdb_id': 'tt0468569'},
            {'title': 'Interstellar', 'duration': 169, 'imdb_id': 'tt0816692'},
            {'title': 'Avengers: Endgame', 'duration': 181, 'imdb_id': 'tt4154796'},
            {'title': 'The Matrix', 'duration': 136, 'imdb_id': 'tt0133093'},
            {'title': 'Parasite', 'duration': 132, 'imdb_id': 'tt6751668'},
            {'title': 'Joker', 'duration': 122, 'imdb_id': 'tt7286456'},
            {'title': 'Spider-Man: No Way Home', 'duration': 148, 'imdb_id': 'tt10872600'},
        ]

        for m_data in movies_data:
            movie, created = Movie.objects.get_or_create(
                title=m_data['title'],
                defaults={
                    'duration_minutes': m_data['duration'],
                    'imdb_id': m_data['imdb_id']
                }
            )
            if created:
                self.stdout.write(f'Created movie: {movie.title}')
            else:
                self.stdout.write(f'Movie already exists: {movie.title}')

            # Create shows for this movie
            if not Show.objects.filter(movie=movie).exists():
                for i in range(3):
                    time = timezone.now() + timedelta(days=random.randint(0, 3), hours=random.randint(10, 22))
                    Show.objects.create(
                        movie=movie,
                        screen_name=f'Screen {random.randint(1, 5)}',
                        date_time=time,
                        total_seats=random.choice([50, 100, 150])
                    )
                self.stdout.write(f'Created shows for {movie.title}')

        self.stdout.write(self.style.SUCCESS('Data seeding completed!'))
