import { useEffect, useState } from "react";
import {
  getRooms,
  getUsers,
  suggestSlots,
  createBooking,
} from "../api.js";
import { formatTime } from "../dates.js";

export default function SlotFinder({ date, onBooked }) {
  const [rooms, setRooms] = useState([]);
  const [users, setUsers] = useState([]);

  const [roomId, setRoomId] = useState("");
  const [requesterId, setRequesterId] = useState("");
  const [attendeeIds, setAttendeeIds] = useState([]);
  const [duration, setDuration] = useState(30);
  const [title, setTitle] = useState("");

  const [slots, setSlots] = useState([]);
  const [initialLoading, setInitialLoading] = useState(true);
  const [loading, setLoading] = useState(false);
  const [booking, setBooking] = useState(false);

  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [searched, setSearched] = useState(false);

  const busy = initialLoading || loading || booking;

  useEffect(() => {
    Promise.all([getRooms(), getUsers()])
      .then(([roomData, userData]) => {
        setRooms(roomData);
        setUsers(userData);
        setRoomId(roomData[0]?.id || "");
        setRequesterId(userData[0]?.id || "");
      })
      .catch((err) => setError(err.message))
      .finally(() => setInitialLoading(false));
  }, []);

  function resetResults() {
    setSlots([]);
    setSearched(false);
    setError("");
    setSuccess("");
  }

  function toggleAttendee(userId) {
    resetResults();

    setAttendeeIds((previous) =>
      previous.includes(userId)
        ? previous.filter((id) => id !== userId)
        : [...previous, userId]
    );
  }

  async function handleSuggest(event) {
    event.preventDefault();

    resetResults();
    setLoading(true);

    try {
      const response = await suggestSlots(roomId, {
        requester_id: Number(requesterId),
        attendee_ids: attendeeIds,
        duration_minutes: Number(duration),
        date,
      });

      setSlots(response.slots);
      setSearched(true);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function handleBooking(slot) {
    setBooking(true);
    setError("");
    setSuccess("");

    try {
      await createBooking({
        room_id: Number(roomId),
        creator_id: Number(requesterId),
        title: title.trim() || "Meeting",
        attendee_ids: attendeeIds,
        start: slot.start,
        end: slot.end,
      });

      setSlots([]);
      setSearched(false);
      setSuccess("Meeting booked successfully!");

      onBooked();
    } catch (err) {
      if (err.status === 409) {
        setSlots([]);
        setSearched(false);

        setError(
          "This slot is no longer available. Please find slots again."
        );

        onBooked();
      } else {
        setError(err.message);
      }
    } finally {
      setBooking(false);
    }
  }

  return (
    <section className="card slot-finder">
      <h2>Find a meeting slot</h2>

      <p className="muted">
        Selected date: {date} · All times in IST
      </p>

      <form onSubmit={handleSuggest}>
        <fieldset disabled={busy}>

          <div className="form-grid">
            <label>
              Room
              <select
                value={roomId}
                required
                onChange={(e) => {
                  setRoomId(e.target.value);
                  resetResults();
                }}
              >
                {rooms.map((room) => (
                  <option key={room.id} value={room.id}>
                    {room.name}
                  </option>
                ))}
              </select>
            </label>

            <label>
              Requester
              <select
                value={requesterId}
                required
                onChange={(e) => {
                  setRequesterId(e.target.value);
                  resetResults();
                }}
              >
                {users.map((user) => (
                  <option key={user.id} value={user.id}>
                    {user.name} ({user.role})
                  </option>
                ))}
              </select>
            </label>

            <label>
              Duration
              <select
                value={duration}
                onChange={(e) => {
                  setDuration(Number(e.target.value));
                  resetResults();
                }}
              >
                {Array.from(
                  { length: 16 },
                  (_, index) => (index + 1) * 15
                ).map((minutes) => (
                  <option key={minutes} value={minutes}>
                    {minutes} minutes
                  </option>
                ))}
              </select>
            </label>

            <label>
              Meeting title
              <input
                type="text"
                value={title}
                maxLength={200}
                placeholder="Enter meeting title"
                onChange={(e) => setTitle(e.target.value)}
              />
            </label>
          </div>

          <h3>Attendees</h3>

          <div className="attendee-list">
            {users.map((user) => (
              <label key={user.id}>
                <input
                  type="checkbox"
                  checked={attendeeIds.includes(user.id)}
                  onChange={() => toggleAttendee(user.id)}
                />
                {user.name}
              </label>
            ))}
          </div>

          <button
            className="primary-button"
            type="submit"
            disabled={busy || !roomId || !requesterId || !date}
          >
            {loading ? "Finding slots..." : "Find Slots"}
          </button>

        </fieldset>
      </form>

      {initialLoading && (
        <p className="muted">Loading rooms and users...</p>
      )}

      {error && <p className="error" role="alert">{error}</p>}

      {success && <p className="success" role="status">{success}</p>}

      {searched && slots.length === 0 && (
        <p className="muted">
          No available slots for the selected criteria.
        </p>
      )}

      {slots.length > 0 && (
        <div className="suggested-slots">
          <h3>Available slots</h3>

          {slots.map((slot) => (
            <div className="slot-row" key={slot.start}>
              <strong>
                {formatTime(slot.start)} – {formatTime(slot.end)}
              </strong>

              <button
                className="primary-button"
                disabled={busy}
                onClick={() => handleBooking(slot)}
              >
                {booking ? "Booking..." : "Book Slot"}
              </button>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}