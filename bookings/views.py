from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth.models import User
from django.db import transaction, IntegrityError
from django.shortcuts import get_object_or_404, render
from .models import Movie, Show, Booking, Screen, Reservation
from .serializers import UserSerializer, MovieSerializer, ShowSerializer, BookingSerializer, ScreenSerializer
from drf_spectacular.utils import extend_schema, OpenApiParameter

def index(request):
    return render(request, 'bookings/index.html')

class SignupView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.AllowAny]

class MovieListView(generics.ListAPIView):
    queryset = Movie.objects.all()
    serializer_class = MovieSerializer
    permission_classes = [permissions.AllowAny]

class RecentMovieListView(generics.ListAPIView):
    serializer_class = MovieSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        return Movie.objects.order_by('-id')[:5]

class ShowListView(generics.ListAPIView):
    serializer_class = ShowSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        movie_id = self.kwargs['movie_id']
        return Show.objects.filter(movie_id=movie_id)

class BookSeatView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        request=OpenApiParameter(name='seat_number', description='Seat number to book', required=True, type=int),
        responses={
            201: BookingSerializer, 
            400: OpenApiParameter(name='error', description='Error message', type=str)
        },
        description="Book a specific seat for a show."
    )
    def post(self, request, show_id):
        show = get_object_or_404(Show, id=show_id)
        seat_number = request.data.get('seat_number')

        if not seat_number:
            return Response({'error': 'seat_number is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            seat_number = int(seat_number)
        except ValueError:
             return Response({'error': 'seat_number must be an integer'}, status=status.HTTP_400_BAD_REQUEST)

        if seat_number < 1 or seat_number > show.total_seats:
            return Response({'error': f'Invalid seat number. Must be between 1 and {show.total_seats}'}, status=status.HTTP_400_BAD_REQUEST)

        # Retry logic for concurrency
        max_retries = 3
        for attempt in range(max_retries):
            try:
                with transaction.atomic():
                    # Check if seat is already booked
                    if Booking.objects.filter(show=show, seat_number=seat_number, status='BOOKED').exists():
                         return Response({'error': 'Seat already booked'}, status=status.HTTP_400_BAD_REQUEST)
                    
                    booking = Booking.objects.create(
                        user=request.user,
                        show=show,
                        seat_number=seat_number,
                        status='BOOKED'
                    )
                    return Response(BookingSerializer(booking).data, status=status.HTTP_201_CREATED)
            except IntegrityError:
                # This catches the unique constraint violation if a race condition occurred
                if attempt == max_retries - 1:
                    return Response({'error': 'Seat already booked (concurrency limit reached)'}, status=status.HTTP_400_BAD_REQUEST)
                continue
        
        return Response({'error': 'Booking failed'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class CancelBookingView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        request=None,
        responses={200: None},
        description="Cancel a booking."
    )
    def post(self, request, booking_id):
        booking = get_object_or_404(Booking, id=booking_id)

        if booking.user != request.user:
            return Response({'error': 'You can only cancel your own bookings'}, status=status.HTTP_403_FORBIDDEN)

        if booking.status == 'CANCELLED':
            return Response({'error': 'Booking is already cancelled'}, status=status.HTTP_400_BAD_REQUEST)

        booking.status = 'CANCELLED'
        booking.save()
        return Response({'message': 'Booking cancelled successfully'}, status=status.HTTP_200_OK)

class MyBookingsView(generics.ListAPIView):
    serializer_class = BookingSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Booking.objects.filter(user=self.request.user)

class ScreenCreateView(generics.CreateAPIView):
    queryset = Screen.objects.all()
    serializer_class = ScreenSerializer
    permission_classes = [permissions.AllowAny]

class ReserveSeatView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request, screen_name):
        screen = get_object_or_404(Screen, name=screen_name)
        seats_requested = request.data.get('seats', {})

        if not seats_requested:
             return Response({'error': 'No seats provided'}, status=status.HTTP_400_BAD_REQUEST)

        # Validate and Reserve
        reserved_seats = []
        try:
            with transaction.atomic():
                for row, seat_nums in seats_requested.items():
                    if row not in screen.seat_info:
                         return Response({'error': f'Row {row} does not exist'}, status=status.HTTP_400_BAD_REQUEST)
                    
                    row_info = screen.seat_info[row]
                    num_seats_in_row = row_info['numberOfSeats']
                    aisle_seats = row_info['aisleSeats']

                    for seat_num in seat_nums:
                        if seat_num < 0 or seat_num >= num_seats_in_row:
                             return Response({'error': f'Seat {seat_num} in row {row} is invalid'}, status=status.HTTP_400_BAD_REQUEST)
                        
                        # Check if already reserved
                        if Reservation.objects.filter(screen=screen, row=row, seat_number=seat_num).exists():
                             return Response({'error': f'Seat {row}{seat_num} is already reserved'}, status=status.HTTP_400_BAD_REQUEST)

                        reservation = Reservation.objects.create(screen=screen, row=row, seat_number=seat_num)
                        reserved_seats.append(f"{row}{seat_num}")
        
        except Exception as e:
             return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        return Response({'message': 'Seats reserved successfully', 'reserved': reserved_seats}, status=status.HTTP_200_OK)

class ScreenSeatsView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request, screen_name):
        screen = get_object_or_404(Screen, name=screen_name)
        status_param = request.query_params.get('status')
        num_seats = request.query_params.get('numSeats')
        choice = request.query_params.get('choice')

        if status_param == 'unreserved':
            available_seats = {}
            for row, info in screen.seat_info.items():
                total_seats = info['numberOfSeats']
                reserved_in_row = Reservation.objects.filter(screen=screen, row=row).values_list('seat_number', flat=True)
                
                available_indices = [i for i in range(total_seats) if i not in reserved_in_row]
                available_seats[row] = available_indices
            
            return Response({'seats': available_seats})

        if num_seats and choice:
            try:
                num_seats = int(num_seats)
                row_char = choice[0]
                seat_num_start = int(choice[1:])
            except (ValueError, IndexError):
                return Response({'error': 'Invalid parameters'}, status=status.HTTP_400_BAD_REQUEST)
            
            if row_char not in screen.seat_info:
                 return Response({'availableSeats': {}})

            row_info = screen.seat_info[row_char]
            total_seats_in_row = row_info['numberOfSeats']
            
            # Simple logic: check if contiguous seats starting from choice are available
            # The requirement "available tickets at a given position" is a bit ambiguous.
            # I'll implement: check if `numSeats` are available starting from `choice`.
            
            available_in_range = []
            reserved_in_row = set(Reservation.objects.filter(screen=screen, row=row_char).values_list('seat_number', flat=True))

            for i in range(seat_num_start, seat_num_start + num_seats):
                if i < total_seats_in_row and i not in reserved_in_row:
                    available_in_range.append(i)
                else:
                    # If any seat in the requested range is not available, we can't fulfill the contiguous block request exactly as asked?
                    # The example response { "availableSeats": { "A": [3, 4] } } suggests returning what IS available.
                    pass
            
            # If we strictly follow the example, it returns available seats.
            # Let's return the available seats within the requested range.
            
            return Response({'availableSeats': {row_char: available_in_range}})

        return Response({'error': 'Invalid query parameters'}, status=status.HTTP_400_BAD_REQUEST)
