from django.db import models
from django.contrib.auth.models import User

class Movie(models.Model):
    title = models.CharField(max_length=255)
    duration_minutes = models.IntegerField()
    imdb_id = models.CharField(max_length=20, blank=True, null=True)

    def __str__(self):
        return self.title

class Show(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='shows')
    screen_name = models.CharField(max_length=100)
    date_time = models.DateTimeField()
    total_seats = models.IntegerField()

    def __str__(self):
        return f"{self.movie.title} - {self.screen_name} - {self.date_time}"

class Booking(models.Model):
    STATUS_CHOICES = [
        ('BOOKED', 'Booked'),
        ('CANCELLED', 'Cancelled'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings')
    show = models.ForeignKey(Show, on_delete=models.CASCADE, related_name='bookings')
    seat_number = models.IntegerField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='BOOKED')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['show', 'seat_number'],
                condition=models.Q(status='BOOKED'),
                name='unique_active_booking'
            )
        ]

    def __str__(self):
        return f"{self.user.username} - {self.show} - Seat {self.seat_number}"

class Screen(models.Model):
    name = models.CharField(max_length=100, unique=True)
    seat_info = models.JSONField()

    def __str__(self):
        return self.name

class Reservation(models.Model):
    screen = models.ForeignKey(Screen, on_delete=models.CASCADE, related_name='reservations')
    row = models.CharField(max_length=5)
    seat_number = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['screen', 'row', 'seat_number'],
                name='unique_seat_reservation'
            )
        ]

    def __str__(self):
        return f"{self.screen.name} - {self.row}{self.seat_number}"
