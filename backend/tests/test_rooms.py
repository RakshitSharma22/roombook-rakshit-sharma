def test_list_rooms(client):
    res = client.get("/rooms")
    assert res.status_code == 200
    assert [r["name"] for r in res.json()] == ["Focus Room", "Board Room", "Huddle"]


def test_create_room(client):
    res = client.post("/rooms", json={"name": "Phone Booth", "capacity": 1})
    assert res.status_code == 201
    assert res.json()["name"] == "Phone Booth"


def test_create_room_duplicate_name(client):
    res = client.post("/rooms", json={"name": "Huddle", "capacity": 3})
    assert res.status_code == 409


def test_list_users(client):
    res = client.get("/users")
    assert res.status_code == 200
    roles = {u["name"]: u["role"] for u in res.json()}
    assert roles["Divya"] == "intern"
    assert roles["Chen"] == "manager"

##Test for Task2
    


def test_suggest_returns_first_three_slots(client):
    res = client.post("/rooms/3/suggest", json={
        "requester_id": 2,
        "attendee_ids": [],
        "duration_minutes": 30,
        "date": "2026-12-07",
    })

    assert res.status_code == 200

    slots = res.json()["slots"]
    assert len(slots) == 3
    assert [slot["start"] for slot in slots] == [
        "2026-12-07T09:30:00+05:30",
        "2026-12-07T09:45:00+05:30",
        "2026-12-07T10:00:00+05:30",
    ]


def test_intern_cannot_suggest_board_room(client):
    res = client.post("/rooms/2/suggest", json={
        "requester_id": 4,
        "attendee_ids": [],
        "duration_minutes": 30,
        "date": "2026-12-07",
    })

    assert res.status_code == 403


def test_suggest_rejects_invalid_duration(client):
    res = client.post("/rooms/3/suggest", json={
        "requester_id": 2,
        "attendee_ids": [],
        "duration_minutes": 40,
        "date": "2026-12-07",
    })

    assert res.status_code == 422


def test_suggest_returns_no_slots_on_weekend(client):
    res = client.post("/rooms/3/suggest", json={
        "requester_id": 2,
        "attendee_ids": [],
        "duration_minutes": 30,
        "date": "2026-12-12",
    })

    assert res.status_code == 200
    assert res.json()["slots"] == []


def test_suggest_avoids_attendee_conflicts(client):
    res = client.post("/rooms/3/suggest", json={
        "requester_id": 1,
        "attendee_ids": [3],
        "duration_minutes": 30,
        "date": "2026-12-07",
    })

    assert res.status_code == 200

    for slot in res.json()["slots"]:
        start = slot["start"]
        # Chen has a booking from 10:00 to 11:30.
        assert not (
            start >= "2026-12-07T10:00:00+05:30"
            and start < "2026-12-07T11:30:00+05:30"
        )


def test_suggest_respects_cleaning_buffer(client):
    res = client.post("/rooms/1/suggest", json={
        "requester_id": 2,
        "attendee_ids": [],
        "duration_minutes": 30,
        "date": "2026-12-07",
    })

    assert res.status_code == 200
    slots = res.json()["slots"]

    assert slots[0]["start"] == "2026-12-07T11:45:00+05:30"

def test_suggest_avoids_lunch_for_long_meeting(client):
    res = client.post("/rooms/2/suggest", json={
        "requester_id": 2,
        "attendee_ids": [],
        "duration_minutes": 45,
        "date": "2026-12-07",
    })

    assert res.status_code == 200
    slots = res.json()["slots"]

    assert slots[0]["start"] == "2026-12-07T14:00:00+05:30"



def test_suggest_allows_short_meeting_during_lunch(client):
    res = client.post("/rooms/2/suggest", json={
        "requester_id": 2,
        "attendee_ids": [],
        "duration_minutes": 30,
        "date": "2026-12-07",
    })

    assert res.status_code == 200
    slots = res.json()["slots"]

    assert slots[0]["start"] == "2026-12-07T13:15:00+05:30"