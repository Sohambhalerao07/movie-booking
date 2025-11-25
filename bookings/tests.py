from django.test import TransactionTestCase
from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from .models import Movie, Show, Booking
import threading

class BookingTests(TransactionTestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username='testuser', password='password')
        self.client.force_authenticate(user=self.user)
        
        self.movie = Movie.objects.create(title='Inception', duration_minutes=148)
        self.show = Show.objects.create(
            movie=self.movie,
            screen_name='Screen 1',
            date_time='2023-12-01T18:00:00Z',
            total_seats=10
        )
        self.book_url = reverse('book-seat', args=[self.show.id])

    def test_book_seat_success(self):
        response = self.client.post(self.book_url, {'seat_number': 1}, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Booking.objects.filter(show=self.show, seat_number=1, status='BOOKED').exists())

    def test_double_booking_prevention(self):
        # First booking
        self.client.post(self.book_url, {'seat_number': 1}, format='json')
        
        # Second booking for same seat
        response = self.client.post(self.book_url, {'seat_number': 1}, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Seat already booked', str(response.data))

    def test_overbooking_prevention(self):
        response = self.client.post(self.book_url, {'seat_number': 11}, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Invalid seat number', str(response.data))

    def test_cancel_booking(self):
        # Book first
        response = self.client.post(self.book_url, {'seat_number': 1}, format='json')
        booking_id = response.data['id']
        
        # Cancel
        cancel_url = reverse('cancel-booking', args=[booking_id])
        response = self.client.post(cancel_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        booking = Booking.objects.get(id=booking_id)
        self.assertEqual(booking.status, 'CANCELLED')

    def test_book_cancelled_seat(self):
        # Book and cancel
        self.client.post(self.book_url, {'seat_number': 1}, format='json')
        booking = Booking.objects.get(seat_number=1)
        booking.status = 'CANCELLED'
        booking.save()
        
        # Book again
        response = self.client.post(self.book_url, {'seat_number': 1}, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Booking.objects.filter(show=self.show, seat_number=1, status='BOOKED').count(), 1)

    def test_concurrency(self):
        # Attempt to book the same seat from multiple threads
        def book_seat():
            # Create a new client/connection for each thread
            import django.db
            django.db.connections.close_all()
            client = APIClient()
            client.force_authenticate(user=self.user)
            client.post(self.book_url, {'seat_number': 5}, format='json')

        threads = []
        for _ in range(5):
            t = threading.Thread(target=book_seat)
            threads.append(t)
            t.start()
        
        for t in threads:
            t.join()
            
        # Only one should succeed
        self.assertEqual(Booking.objects.filter(show=self.show, seat_number=5, status='BOOKED').count(), 1)
