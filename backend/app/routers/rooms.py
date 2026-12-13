from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import Booking, Room, User
from ..schemas import RoomIn, RoomOut, SuggestIn, SuggestOut
from ..scheduling import overlaps

router = APIRouter(prefix="/rooms", tags=["rooms"])


@router.get("", response_model=list[RoomOut])
def list_rooms(db: Session = Depends(get_db)):
    return db.scalars(select(Room).order_by(Room.id)).all()


@router.get("/{room_id}", response_model=RoomOut)
def get_room(room_id: int, db: Session = Depends(get_db)):
    room = db.get(Room, room_id)
    if room is None:
        raise HTTPException(status_code=404, detail="Room not found")
    return room


@router.post("", response_model=RoomOut, status_code=201)
def create_room(payload: RoomIn, db: Session = Depends(get_db)):
    room = Room(name=payload.name, capacity=payload.capacity)
    db.add(room)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="A room with that name already exists")
    return room



##Task -2 Code

IST = ZoneInfo("Asia/Kolkata")


def suggest_slots(room, requester, attendees, payload, db):
    meeting_duration = timedelta(minutes=payload.duration_minutes)

    day_start = datetime.combine(payload.date, time(9, 30))
    day_end = datetime.combine(payload.date, time(18, 30))

    # Fetch all bookings for this date.
    bookings = db.scalars(
        select(Booking).where(
            Booking.start < day_end,
            Booking.end > day_start,
        )
    ).all()

    # Room bookings, including cleaning buffer where applicable.
    room_bookings = []
    for booking in bookings:
        if booking.room_id != room.id:
            continue

        existing_duration = booking.end - booking.start
        buffer = (
            timedelta(minutes=15)
            if existing_duration > timedelta(minutes=60)
            else timedelta(0)
        )
        room_bookings.append(
            (booking.start, booking.end + buffer)
        )

    # Existing bookings attended by any requested attendee.
    attendee_ids = {user.id for user in attendees}
    attendee_bookings = []

    for booking in bookings:
        booked_attendee_ids = {
            attendee.id for attendee in booking.attendees
        }
        if attendee_ids.intersection(booked_attendee_ids):
            attendee_bookings.append((booking.start, booking.end))

    slots = []
    candidate = day_start

    while candidate + meeting_duration <= day_end:
        candidate_end = candidate + meeting_duration

        # Lunch restriction: meetings longer than 30 minutes
        # cannot overlap 13:00–14:00.
        lunch_start = datetime.combine(payload.date, time(13, 0))
        lunch_end = datetime.combine(payload.date, time(14, 0))

        overlaps_lunch = overlaps(
            candidate, candidate_end, lunch_start, lunch_end
        )

        if payload.duration_minutes > 30 and overlaps_lunch:
            candidate += timedelta(minutes=15)
            continue
        
        # Cleaning buffer for proposed meeting
        candidate_room_end = candidate_end

        if payload.duration_minutes > 60:
          candidate_room_end += timedelta(minutes=15)


        room_conflict = any(
            overlaps(candidate, candidate_end, start, end)
            for start, end in room_bookings 
        )

        attendee_conflict = any(
            overlaps(candidate, candidate_end, start, end)
            for start, end in attendee_bookings
        )

        if not room_conflict and not attendee_conflict:
            slots.append({
                "start": candidate.replace(tzinfo=IST),
                "end": candidate_end.replace(tzinfo=IST),
            })

            if len(slots) == 3:
                break

        candidate += timedelta(minutes=15)

    return slots


@router.post("/{room_id}/suggest", response_model=SuggestOut)
def suggest_room_slots(
    room_id: int,
    payload: SuggestIn,
    db: Session = Depends(get_db),
):
    room = db.get(Room, room_id)
    if room is None:
        raise HTTPException(status_code=404, detail="Room not found")

    requester = db.get(User, payload.requester_id)
    if requester is None:
        raise HTTPException(status_code=404, detail="Requester not found")

    attendee_ids = set(payload.attendee_ids)
    attendees = db.scalars(
        select(User).where(User.id.in_(attendee_ids))
    ).all()

    if len(attendees) != len(attendee_ids):
        raise HTTPException(status_code=400, detail="Unknown attendee")

    if room.name == "Board Room" and requester.role == "intern":
        raise HTTPException(
            status_code=403,
            detail="Interns cannot book the Board Room",
        )

    if payload.date.weekday() >= 5:
        return {"slots": []}

    slots = suggest_slots(room, requester, attendees, payload, db)
    return {"slots": slots}
