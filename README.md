# EventHub

EventHub is a backend REST API built with Django and Django REST Framework (DRF) for a simplified event ticketing platform. It supports browsing and filtering events, reserving seats with validation and seat deduction, and cancelling reservations with seat restoration.

## Project Structure

```text
eventhub/
├── manage.py
├── eventhub/
│   ├── settings.py
│   └── urls.py
├── events/
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   ├── middleware.py
│   └── migrations/
├── db.sqlite3
└── requirements.txt
```

## How to Run the Project

1. **Create and activate a virtual environment, then install dependencies**
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
   *(Or if using `uv`: `uv venv && uv pip install -r requirements.txt`)*

2. **Apply database migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

3. **Verify middleware & logging**
   Ensure `'events.middleware.RequestLoggingMiddleware'` is registered in `MIDDLEWARE` inside `eventhub/settings.py`. Every request logs method, path, response status code, and duration to the terminal.

4. **Start the development server**
   ```bash
   python manage.py runserver
   ```
   The API root is available at `http://127.0.0.1:8000/api/`.

## Endpoints

### Events (`/api/events/`)
- `GET /api/events/` — List all events. Supports optional query parameters:
  - `?status=<status>` (e.g., `upcoming`, `ongoing`, `completed`, `cancelled`)
  - `?venue=<text>` (case-insensitive partial match on `venue`)
- `POST /api/events/` — Create a new event. Validates that `available_seats` does not exceed `total_seats`.
- `GET /api/events/<id>/` — Retrieve a single event, including computed `reservations_count` (count of `confirmed` reservations).
- `PUT /api/events/<id>/` & `PATCH /api/events/<id>/` — Update an event.
- `DELETE /api/events/<id>/` — Delete an event and its associated reservations.

### Reservations (`/api/reservations/`)
- `GET /api/reservations/` — List reservations. Supports optional `?event_id=<id>` filtering.
- `POST /api/reservations/` — Create a reservation (`status` defaults to `confirmed`). Validates `seats_reserved >= 1`, event status (`upcoming` or `ongoing`), and seat availability; deducts `seats_reserved` from `event.available_seats`.
- `GET /api/reservations/<id>/` — Retrieve a single reservation.
- `PUT /api/reservations/<id>/` & `PATCH /api/reservations/<id>/` — Update a reservation.
- `DELETE /api/reservations/<id>/` — Delete a reservation.
- `POST /api/reservations/<id>/cancel/` — Custom action that marks a `confirmed` reservation as `cancelled` and refunds `seats_reserved` back to `event.available_seats` (returns `400` if already cancelled).

## Sample Requests

- **Create Event (`POST /api/events/`)**
  ```json
  {
    "title": "PyCon India 2025",
    "venue": "NIMHANS Convention Centre, Bangalore",
    "date": "2025-09-20",
    "total_seats": 500,
    "available_seats": 500,
    "status": "upcoming"
  }
  ```

- **Reserve Seats (`POST /api/reservations/`)**
  ```json
  {
    "event": 1,
    "attendee_name": "Priya Sharma",
    "attendee_email": "priya@example.com",
    "seats_reserved": 2
  }
  ```

- **Cancel Reservation (`POST /api/reservations/1/cancel/`)**
  No request body required.

## Design Decision & Rationale

- **Seat deduction inside `ReservationSerializer.create()` and full-reservation refunds on `cancel()`:**
  Deducting `event.available_seats` inside `create()` keeps reservation creation and inventory updates co-located in the write path, while treating `/reservations/{id}/cancel/` as an all-or-nothing state transition (`confirmed` -> `cancelled`) keeps cancellation semantics predictable and audit-friendly. For high-concurrency production traffic, the next step is wrapping both the read-check and seat updates in `transaction.atomic()` with row-level locking (`select_for_update()`) to prevent race conditions.