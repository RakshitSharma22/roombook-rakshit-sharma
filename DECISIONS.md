# Technical Decisions

## Task 1 — Back-to-back bookings

- Used half-open intervals `[start, end)` so adjacent bookings are allowed.
- Replaced inclusive overlap comparisons with strict comparisons.
- Added a regression test to verify that a meeting can start immediately after an existing meeting ends.

## Other identified problems

| Problem | Severity |
|---|---|
| Concurrent requests may create overlapping bookings | High |
| Attendee conflicts are not validated during booking creation | High |
| Cleaning buffer is not enforced during booking creation | High |
| Office hours and lunch restrictions are not consistently enforced | High |
| Room capacity is not validated | Medium |

## AI usage — Task 1

- Used ChatGPT  assist with regression test preparation.
- An initial AI-generated test used 11:00–12:00, which overlapped an existing 10:00–11:30 booking. I corrected the test to use 11:30–12:30 to validate the actual boundary condition.


## Task 2 — Slot Suggestions

### Technical Decisions
- Implemented `POST /rooms/{room_id}/suggest` to return the earliest three available slots.
- Used a simple 15-minute scanning approach because the scheduling window is small.
- Used set intersection to identify attendee conflicts across all rooms.
- Reused the existing overlap function for conflict detection.

### Assumptions
- All timings follow IST and defined office hours.
- The requester is considered an attendee only when explicitly selected.
- Cleaning buffers apply to rooms, not attendees.
- Suggested slots are alternatives, not confirmed reservations.

### Testing
- Added tests for slot availability, attendee conflicts, cleaning buffers, lunch restrictions, weekends, invalid durations, and intern restrictions.

### Limitations
- Room capacity validation is not implemented.
- Availability may change between suggestion and booking.
- Booking creation does not enforce all suggestion rules.

### AI Usage
- Used ChatGPT for API design, and test preparation.
- Reviewed and manually implemented the suggested changes.

## Task 3 — Prevent Double Booking

### Technical Decisions
- Used SQLite's `BEGIN IMMEDIATE` transaction to prevent concurrent overlapping room bookings.
- Acquired the write lock before checking existing bookings to avoid race conditions.
- Returned HTTP 409 Conflict when an overlapping booking was detected.
- Added transaction rollback for failed booking requests.
- Preferred database-level locking over application-level locks to support multiple application processes.

### Testing
- Used a file-based SQLite test database with separate connections.
- Added a concurrency test using two simultaneous booking requests.
- Verified that exactly one request succeeds with HTTP 201 and the other returns HTTP 409.

### Limitations
- SQLite uses database-level write locking, which limits concurrent write operations.
- The current implementation is SQLite-specific.


### AI Usage
- Used ChatGPT to explore concurrency handling approaches and prepare the concurrent booking test.
- Reviewed, implemented, and tested the changes manually.


## Task 4 — Meeting Slot Finder UI

### Technical Decisions
- Created a reusable React component for finding and booking meeting slots.
- Used React hooks for form state, API integration, and loading states.
- Reused the existing date navigation and booking list components.
- Used a callback and refresh key to update the booking list without reloading the page.
- Handled stale slots using HTTP 409 responses and prompted users to search again.

### Assumptions
- Empty attendee lists are allowed for room-only reservations.
- Changing scheduling criteria clears previously suggested slots.
- All meeting times are displayed in IST.

### Limitations
- Frontend functionality is tested manually.
- Suggested slots are not reserved until booking succeeds.

### AI Usage
- Used ChatGPT to assist with component design, API integration, and debugging.
- Reviewed and manually implemented the suggested changes.

## Future Improvements — With More Time

### Functional Improvements

- **Room Capacity Validation:** Validate the number of attendees against the selected room's capacity before suggesting slots or creating bookings.
- **Past Date Validation:** Prevent users from scheduling meetings on past dates or selecting time slots that have already passed.
- **Room Management:** Add a dedicated UI for creating rooms, viewing room details, and managing existing rooms.
- **Booking Management:** Allow users to cancel, edit, or reschedule existing meetings.
- **Requester Availability:** Automatically include the requester in availability checks when they are expected to attend the meeting.
- **Booking Validation:** Revalidate attendee availability, cleaning buffers, office hours, lunch restrictions, and intern restrictions during booking creation.
- **Room Filtering:** Allow users to filter available rooms based on capacity and meeting requirements.
- **Meeting Notifications:** Notify attendees when a meeting is scheduled, updated, or cancelled.

### Technical Improvements

- **Reusable Validation:** Move common scheduling rules into a shared service to avoid duplicate validation logic.
- **Database Concurrency:** Support PostgreSQL with more granular locking for better scalability.
- **Authentication and Authorization:** Introduce user authentication and role-based permissions for booking and room management.
- **Frontend Testing:** Add automated tests for form validation, booking workflows, and stale slot handling.
- **User Experience:** Improve form validation, calendar-based navigation, and visual representation of room availability.

These improvements were kept outside the current implementation to prioritize the core assignment requirements within the given time constraints.