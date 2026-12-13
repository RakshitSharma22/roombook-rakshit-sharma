import { useState } from "react";
import DateNav from "./components/DateNav.jsx";
import RoomList from "./components/RoomList.jsx";
import BookingList from "./components/BookingList.jsx";
import SlotFinder from "./components/SlotFinder.jsx";

const FIRST_SEEDED_DAY = "2026-12-07";

export default function App() {
  const [date, setDate] = useState(FIRST_SEEDED_DAY);
  const [refreshKey, setRefreshKey] = useState(0);

  function handleBookingSuccess() {
    setRefreshKey((previous) => previous + 1);
  }

  return (
    <main>
      <header>
        <h1>RoomBook</h1>
        <DateNav date={date} onChange={setDate} />
      </header>
      <SlotFinder
        key={date}
        date={date}
        onBooked={handleBookingSuccess}
      />
      <div className="layout">
        <RoomList />
        <BookingList date={date} refreshKey={refreshKey} />
      </div>
    </main>
  );
}
