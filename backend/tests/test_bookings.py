from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
def test_list_bookings_for_date(client):
    res = client.get("/bookings", params={"date": "2026-12-07"})
    assert res.status_code == 200
    bookings = res.json()
    assert len(bookings) == 8
    starts = [b["start"] for b in bookings]
    assert starts == sorted(starts)


def test_list_bookings_for_room(client):
    res = client.get("/bookings", params={"date": "2026-12-07", "room_id": 3})
    assert [b["title"] for b in res.json()] == ["Standup sync", "Retro"]


def test_create_booking(client):
    res = client.post(
        "/bookings",
        json={
            "room_id": 3,
            "creator_id": 2,
            "title": "Pairing",
            "attendee_ids": [2, 6],
            "start": "2026-12-07T15:00:00",
            "end": "2026-12-07T15:30:00",
        },
    )
    assert res.status_code == 201
    body = res.json()
    assert body["room"]["name"] == "Huddle"
    assert {a["name"] for a in body["attendees"]} == {"Ben", "Farah"}


def test_overlapping_booking_is_rejected(client):
    res = client.post(
        "/bookings",
        json={
            "room_id": 1,
            "creator_id": 1,
            "attendee_ids": [1],
            "start": "2026-12-07T10:30:00",
            "end": "2026-12-07T11:00:00",
        },
    )
    assert res.status_code == 409


def test_end_must_be_after_start(client):
    res = client.post(
        "/bookings",
        json={
            "room_id": 1,
            "creator_id": 1,
            "start": "2026-12-07T11:00:00",
            "end": "2026-12-07T10:00:00",
        },
    )
    assert res.status_code == 422


def test_unknown_room(client):
    res = client.post(
        "/bookings",
        json={
            "room_id": 99,
            "creator_id": 1,
            "start": "2026-12-07T10:00:00",
            "end": "2026-12-07T11:00:00",
        },
    )
    assert res.status_code == 404


def test_unknown_attendee(client):
    res = client.post(
        "/bookings",
        json={
            "room_id": 3,
            "creator_id": 1,
            "attendee_ids": [42],
            "start": "2026-12-07T15:00:00",
            "end": "2026-12-07T15:30:00",
        },
    )
    assert res.status_code == 400


## Fix -1
def test_back_to_back_booking_allowed(client):
    res = client.post(
        "/bookings",
        json={
            "room_id": 1,
            "creator_id": 2,
            "title": "Back to back meeting",
            "attendee_ids": [2],
            "start": "2026-12-07T11:30:00",
            "end": "2026-12-07T12:30:00",
        },
    )

    assert res.status_code == 201
    assert res.json()["title"] == "Back to back meeting"    


#TASK-3
def test_concurrent_booking_prevents_double_booking(client):
    barrier = Barrier(2)

    payload = {
        "room_id": 3,
        "creator_id": 2,
        "title": "Concurrent meeting",
        "attendee_ids": [2],
        "start": "2026-12-07T15:00:00",
        "end": "2026-12-07T15:30:00",
    }

    def book_room():
        barrier.wait(timeout=5)
        response = client.post("/bookings", json=payload)
        return response.status_code

    with ThreadPoolExecutor(max_workers=2) as executor:
        future1 = executor.submit(book_room)
        future2 = executor.submit(book_room)

        results = [
            future1.result(),
            future2.result()
        ]

    assert sorted(results) == [201, 409]

    response = client.get(
        "/bookings",
        params={
            "date": "2026-12-07",
            "room_id": 3
        }
    )

    assert response.status_code == 200

    bookings = [
        booking for booking in response.json()
        if booking["title"] == "Concurrent meeting"
    ]

    assert len(bookings) == 1    