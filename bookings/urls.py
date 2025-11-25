from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views import (
    index, SignupView, MovieListView, RecentMovieListView, ShowListView, BookSeatView, 
    CancelBookingView, MyBookingsView, ScreenCreateView, ReserveSeatView, ScreenSeatsView
)

urlpatterns = [
    path('', index, name='index'),
    path('signup/', SignupView.as_view(), name='signup'),
    path('login/', TokenObtainPairView.as_view(), name='login'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    path('movies/', MovieListView.as_view(), name='movie-list'),
    path('movies/recent/', RecentMovieListView.as_view(), name='recent-movie-list'),
    path('movies/<int:movie_id>/shows/', ShowListView.as_view(), name='show-list'),
    
    path('shows/<int:show_id>/book/', BookSeatView.as_view(), name='book-seat'),
    path('bookings/<int:booking_id>/cancel/', CancelBookingView.as_view(), name='cancel-booking'),
    path('my-bookings/', MyBookingsView.as_view(), name='my-bookings'),

    path('screens', ScreenCreateView.as_view(), name='create-screen'),
    path('screens/<str:screen_name>/reserve', ReserveSeatView.as_view(), name='reserve-seat'),
    path('screens/<str:screen_name>/seats', ScreenSeatsView.as_view(), name='screen-seats'),
]
