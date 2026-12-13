# RoomBook

A meeting-room booking application built with FastAPI, SQLAlchemy, SQLite, and React.

The application allows users to find available meeting slots, check room and attendee availability, and book meetings while preventing concurrent overlapping room bookings.

The original assignment requirements are available in [ASSIGNMENT.md](ASSIGNMENT.md).

Technical decisions, assumptions, trade-offs, limitations, and AI usage are documented in [DECISIONS.md](DECISIONS.md).

## Features

- Back-to-back meeting bookings using half-open time intervals.
- Available meeting slot suggestions.
- Room and attendee conflict detection.
- Office hours, lunch, cleaning buffer, and intern restrictions for slot suggestions.
- Transaction-based protection against concurrent double bookings.
- Interactive meeting slot finder.
- One-click booking from suggested slots.
- Automatic booking list refresh.
- Loading, error, success, and stale slot handling.

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, FastAPI |
| ORM | SQLAlchemy |
| Database | SQLite |
| Frontend | React, Vite |
| Testing | Pytest |

## Requirements

- Python 3.11+
- Node.js 18+
- npm

SQLite is used as the default database. Docker is not required.

## Backend Setup

From the project root:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m app.seed
uvicorn app.main:app --reload
```

The seed command resets the database and loads sample data.

- Backend API: http://localhost:8000
- Swagger documentation: http://localhost:8000/docs

### Database Configuration

The application uses a local SQLite database by default.

Concurrent booking requests are handled using SQLite's `BEGIN IMMEDIATE` transaction to ensure that room conflict validation and booking creation happen within a protected transaction.

The current concurrency implementation is SQLite-specific. PostgreSQL would require a different locking strategy.

### Settings

| Variable | Default | Description |
|---|---|---|
| `DATABASE_URL` | `sqlite:///./roombook.db` | SQLAlchemy database URL |
| `SIMULATED_LATENCY_MS` | `800` | Adds a random delay to GET requests. Set to `0` to disable it. |

## Frontend Setup

Open a separate terminal from the project root:

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173.

The Vite development server proxies `/api/*` requests to the backend running on port 8000.

### Production Build

```bash
cd frontend
npm run build
```

## How to Use

1. Select a date using the date navigation.
2. Select a meeting room and requester.
3. Select attendees and meeting duration.
4. Enter an optional meeting title.
5. Click **Find Slots** to view available meeting slots.
6. Click **Book Slot** to reserve a meeting.
7. The booking list automatically refreshes after successful booking.

If a suggested slot becomes unavailable before booking, the application displays a conflict message and prompts the user to find slots again.

## Scheduling Rules

The slot suggestion API applies the following rules:

- All meeting timings follow IST (Asia/Kolkata).
- Working days are Monday to Friday.
- Office hours are 09:30–18:30.
- Meeting durations range from 15 to 240 minutes in multiples of 15.
- Meeting start times follow 15-minute boundaries.
- Room bookings must not overlap.
- Selected attendees must be available across all rooms.
- Meetings longer than 60 minutes require a 15-minute room cleaning buffer.
- Meetings longer than 30 minutes cannot overlap the lunch period of 13:00–14:00.
- Interns cannot request bookings for the Board Room.
- A maximum of three earliest available slots is returned.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/rooms` | List all rooms |
| GET | `/rooms/{id}` | Get room details |
| POST | `/rooms` | Create a room |
| GET | `/users` | List all users |
| GET | `/bookings` | List bookings with optional date and room filters |
| POST | `/bookings` | Create a meeting booking |
| POST | `/rooms/{room_id}/suggest` | Find available meeting slots |

### Find Available Slots

**Endpoint:** `POST /rooms/3/suggest`

```bash
curl -X POST http://localhost:8000/rooms/3/suggest \
  -H 'Content-Type: application/json' \
  -d '{
    "requester_id": 2,
    "attendee_ids": [1, 2],
    "duration_minutes": 45,
    "date": "2026-12-07"
  }'
```

Example response:

```json
{
  "slots": [
    {
      "start": "2026-12-07T10:00:00+05:30",
      "end": "2026-12-07T10:45:00+05:30"
    },
    {
      "start": "2026-12-07T10:15:00+05:30",
      "end": "2026-12-07T11:00:00+05:30"
    },
    {
      "start": "2026-12-07T10:30:00+05:30",
      "end": "2026-12-07T11:15:00+05:30"
    }
  ]
}
```

Actual results depend on existing bookings.

### Create a Booking

```bash
curl -X POST http://localhost:8000/bookings \
  -H 'Content-Type: application/json' \
  -d '{
    "room_id": 3,
    "creator_id": 2,
    "title": "Team Meeting",
    "attendee_ids": [2],
    "start": "2026-12-07T12:15:00+05:30",
    "end": "2026-12-07T12:45:00+05:30"
  }'
```

Returns:

- `201 Created` — Booking created successfully.
- `409 Conflict` — The room is already booked for the requested interval.

### Get Bookings

```bash
curl -s "http://localhost:8000/bookings?date=2026-12-07&room_id=3"
```

Both date and room filters are optional.

## Running Tests

From the project root:

```bash
cd backend
source .venv/bin/activate
python -m pytest -v
```

Tests use an isolated temporary file-based SQLite database with sample data from `app/seed.py`.

### Test Coverage

- Existing room and booking operations.
- Back-to-back booking validation.
- Overlapping booking validation.
- Available slot suggestions.
- Attendee availability.
- Cleaning buffer restrictions.
- Lunch restrictions.
- Weekend restrictions.
- Invalid meeting durations.
- Intern restrictions.
- Concurrent booking conflict handling.

The concurrency test verifies that two simultaneous overlapping booking requests result in exactly one successful booking and one conflict response.

## Sample Data

Running `python -m app.seed` loads six users, three rooms, and sample bookings.

Most bookings are on Monday, **2026-12-07**, which is also the default date displayed by the frontend.

### Users

| ID | Name | Role |
|---|---|---|
| 1 | Asha | Employee |
| 2 | Ben | Employee |
| 3 | Chen | Manager |
| 4 | Divya | Intern |
| 5 | Eli | Employee |
| 6 | Farah | Employee |

### Rooms

| ID | Room | Capacity |
|---|---|---|
| 1 | Focus Room | 4 |
| 2 | Board Room | 12 |
| 3 | Huddle | 6 |

## Assignment Implementation

| Task | Implementation |
|---|---|
| Task 1 | Fix back-to-back booking validation |
| Task 2 | Implement available slot suggestion API |
| Task 3 | Prevent concurrent double bookings |
| Task 4 | Implement meeting slot finder UI |
| Task 5 | Document technical decisions and AI usage |

## Known Limitations

- Room capacity validation is not implemented.
- Booking creation does not revalidate all business rules enforced by the slot suggestion API.
- Requester availability is checked only when the requester is explicitly selected as an attendee.
- Suggested slots are not reserved until booking succeeds.
- SQLite's database-level write locking limits concurrent write throughput.
- Frontend functionality is tested manually.

Further improvements and technical trade-offs are documented in [DECISIONS.md](DECISIONS.md).
