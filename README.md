# Movie Ticket Booking System

A backend system for booking movie tickets built with Django and Django REST Framework.

## Features

- **Authentication**: User registration and login with JWT.
- **Movies & Shows**: Browse movies and available shows.
- **Booking**: Book seats with concurrency handling to prevent double booking.
- **Cancellation**: Cancel bookings and free up seats.
- **Documentation**: Interactive API documentation with Swagger.

## Tech Stack

- Python 3.x
- Django 5.x
- Django REST Framework
- SimpleJWT (Authentication)
- drf-spectacular (Swagger)
- SQLite (Database)

## Setup Instructions

1.  **Clone the repository** (if applicable) or navigate to the project directory.

2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Apply Migrations**:
    ```bash
    python manage.py migrate
    ```

4.  **Run the Server**:
    ```bash
    python manage.py runserver
    ```

5.  **Access the Application**:
    - API Root: `http://127.0.0.1:8000/`
    - Swagger UI: `http://127.0.0.1:8000/swagger/`

## API Usage

### Authentication

1.  **Signup**: `POST /signup/`
    - Body: `{"username": "youruser", "password": "yourpassword", "email": "email@example.com"}`
2.  **Login**: `POST /login/`
    - Body: `{"username": "youruser", "password": "yourpassword"}`
    - Response: `{"access": "JWT_TOKEN", "refresh": "REFRESH_TOKEN"}`

**Note**: For all subsequent requests, include the `Authorization` header:
`Authorization: Bearer <JWT_TOKEN>`

### Booking Flow

1.  **List Movies**: `GET /movies/`
2.  **List Shows for a Movie**: `GET /movies/<movie_id>/shows/`
3.  **Book a Seat**: `POST /shows/<show_id>/book/`
    - Body: `{"seat_number": 1}`
4.  **My Bookings**: `GET /my-bookings/`
5.  **Cancel Booking**: `POST /bookings/<booking_id>/cancel/`

## Testing

Run the unit tests to verify booking logic and concurrency handling:

```bash
python manage.py test bookings
```
