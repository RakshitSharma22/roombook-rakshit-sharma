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