import { useEffect, useState } from "react";

const API = "/api";

async function api(path, options) {
  const res = await fetch(API + path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail || "Request failed");
  }
  return res.json();
}

function Toast({ message, type, onClose }) {
  useEffect(() => {
    if (!message) return;
    const t = setTimeout(onClose, 3500);
    return () => clearTimeout(t);
  }, [message, onClose]);

  if (!message) return null;
  return <div className={`toast toast-${type}`}>{message}</div>;
}

function BusCard({ bus }) {
  return (
    <div className="bus-card">
      <div className="bus-card-top">
        <span className="bus-id">#{bus.bus_id}</span>
        <span className="bus-name">{bus.name}</span>
      </div>
      <div className="bus-route">
        {bus.source} <span className="arrow">&rarr;</span> {bus.destination}
      </div>
      <div className="bus-meta">
        <span>Dep: {bus.departure}</span>
        <span>Fare: Rs.{bus.fare}</span>
      </div>
      <div className="seat-row">
        {bus.seats.map((booked, i) => (
          <span key={i} className={`seat ${booked ? "booked" : "free"}`} title={`Seat ${i + 1}`}>
            {i + 1}
          </span>
        ))}
      </div>
      <div className="bus-footer">
        <span>{bus.available_seats}/{bus.total_seats} available</span>
        {bus.waiting_count > 0 && <span className="waitlist-badge">{bus.waiting_count} waiting</span>}
      </div>
    </div>
  );
}

export default function App() {
  const [buses, setBuses] = useState([]);
  const [passengers, setPassengers] = useState([]);
  const [toast, setToast] = useState({ message: "", type: "ok" });

  const [routeSearch, setRouteSearch] = useState({ source: "", destination: "" });
  const [idSearch, setIdSearch] = useState("");
  const [foundBus, setFoundBus] = useState(null);

  const [newBus, setNewBus] = useState({
    bus_id: "", name: "", source: "", destination: "", departure: "", total_seats: "", fare: "",
  });
  const [booking, setBooking] = useState({ bus_id: "", name: "", age: "" });
  const [cancel, setCancel] = useState({ bus_id: "", seat_no: "" });

  const notify = (message, type = "ok") => setToast({ message, type });

  async function loadBuses() {
    try {
      const data = await api("/buses");
      setBuses(data);
    } catch (e) {
      notify(e.message, "err");
    }
  }

  async function loadPassengers() {
    try {
      const data = await api("/passengers");
      setPassengers(data);
    } catch (e) {
      notify(e.message, "err");
    }
  }

  useEffect(() => {
    loadBuses();
    loadPassengers();
  }, []);

  async function handleAddBus(e) {
    e.preventDefault();
    try {
      const payload = {
        ...newBus,
        bus_id: Number(newBus.bus_id),
        total_seats: Number(newBus.total_seats),
        fare: Number(newBus.fare),
      };
      const res = await api("/buses", { method: "POST", body: JSON.stringify(payload) });
      notify(res.message, "ok");
      setNewBus({ bus_id: "", name: "", source: "", destination: "", departure: "", total_seats: "", fare: "" });
      loadBuses();
    } catch (e) {
      notify(e.message, "err");
    }
  }

  async function handleRouteSearch(e) {
    e.preventDefault();
    try {
      const qs = new URLSearchParams(routeSearch).toString();
      const data = await api(`/buses/search?${qs}`);
      setBuses(data);
      notify(`${data.length} bus(es) found on this route.`, "ok");
    } catch (e) {
      notify(e.message, "err");
    }
  }

  async function handleIdSearch(e) {
    e.preventDefault();
    try {
      const data = await api(`/buses/${idSearch}`);
      setFoundBus(data);
      notify(`Bus #${data.bus_id} found (binary search).`, "ok");
    } catch (e) {
      setFoundBus(null);
      notify(e.message, "err");
    }
  }

  async function sortBy(field) {
    try {
      const data = await api(`/buses-sorted/${field}`);
      setBuses(data);
      notify(`Sorted by ${field}.`, "ok");
    } catch (e) {
      notify(e.message, "err");
    }
  }

  async function handleBook(e) {
    e.preventDefault();
    try {
      const payload = { bus_id: Number(booking.bus_id), name: booking.name, age: Number(booking.age) };
      const res = await api("/book", { method: "POST", body: JSON.stringify(payload) });
      notify(res.message, res.ok ? "ok" : "err");
      setBooking({ bus_id: "", name: "", age: "" });
      loadBuses();
      loadPassengers();
    } catch (e) {
      notify(e.message, "err");
    }
  }

  async function handleCancel(e) {
    e.preventDefault();
    try {
      const payload = { bus_id: Number(cancel.bus_id), seat_no: Number(cancel.seat_no) };
      const res = await api("/cancel", { method: "POST", body: JSON.stringify(payload) });
      notify(res.message, res.ok ? "ok" : "err");
      setCancel({ bus_id: "", seat_no: "" });
      loadBuses();
      loadPassengers();
    } catch (e) {
      notify(e.message, "err");
    }
  }

  async function handleUndo() {
    try {
      const res = await api("/undo", { method: "POST" });
      notify(res.message, res.ok ? "ok" : "err");
      loadBuses();
      loadPassengers();
    } catch (e) {
      notify(e.message, "err");
    }
  }

  return (
    <div className="app">
      <Toast message={toast.message} type={toast.type} onClose={() => setToast({ message: "", type: "ok" })} />

      <header className="header">
        <h1>Bus Reservation System</h1>
        <p>Array &middot; Linked List &middot; Stack &middot; Queue &middot; Sorting &middot; Searching</p>
      </header>

      <main className="grid">
        {/* Buses column */}
        <section className="panel">
          <div className="panel-header">
            <h2>Buses</h2>
            <div className="btn-row">
              <button onClick={loadBuses}>Reset / Refresh</button>
              <button onClick={() => sortBy("fare")}>Sort by Fare</button>
              <button onClick={() => sortBy("departure")}>Sort by Departure</button>
            </div>
          </div>

          <form className="inline-form" onSubmit={handleRouteSearch}>
            <input placeholder="Source" value={routeSearch.source}
              onChange={(e) => setRouteSearch({ ...routeSearch, source: e.target.value })} />
            <input placeholder="Destination" value={routeSearch.destination}
              onChange={(e) => setRouteSearch({ ...routeSearch, destination: e.target.value })} />
            <button type="submit">Search Route</button>
          </form>

          <form className="inline-form" onSubmit={handleIdSearch}>
            <input placeholder="Bus ID" value={idSearch} onChange={(e) => setIdSearch(e.target.value)} />
            <button type="submit">Find by ID</button>
          </form>
          {foundBus && (
            <div className="found-bus">
              <BusCard bus={foundBus} />
            </div>
          )}

          <div className="bus-list">
            {buses.map((b) => (
              <BusCard key={b.bus_id} bus={b} />
            ))}
          </div>

          <h3>Add a Bus</h3>
          <form className="stack-form" onSubmit={handleAddBus}>
            <input placeholder="Bus ID" value={newBus.bus_id} onChange={(e) => setNewBus({ ...newBus, bus_id: e.target.value })} required />
            <input placeholder="Bus Name" value={newBus.name} onChange={(e) => setNewBus({ ...newBus, name: e.target.value })} required />
            <input placeholder="Source" value={newBus.source} onChange={(e) => setNewBus({ ...newBus, source: e.target.value })} required />
            <input placeholder="Destination" value={newBus.destination} onChange={(e) => setNewBus({ ...newBus, destination: e.target.value })} required />
            <input placeholder="Departure (HH:MM)" value={newBus.departure} onChange={(e) => setNewBus({ ...newBus, departure: e.target.value })} required />
            <input placeholder="Total Seats" type="number" value={newBus.total_seats} onChange={(e) => setNewBus({ ...newBus, total_seats: e.target.value })} required />
            <input placeholder="Fare" type="number" value={newBus.fare} onChange={(e) => setNewBus({ ...newBus, fare: e.target.value })} required />
            <button type="submit">Add Bus</button>
          </form>
        </section>

        {/* Booking column */}
        <section className="panel">
          <h2>Book a Seat</h2>
          <form className="stack-form" onSubmit={handleBook}>
            <input placeholder="Bus ID" value={booking.bus_id} onChange={(e) => setBooking({ ...booking, bus_id: e.target.value })} required />
            <input placeholder="Passenger Name" value={booking.name} onChange={(e) => setBooking({ ...booking, name: e.target.value })} required />
            <input placeholder="Age" type="number" value={booking.age} onChange={(e) => setBooking({ ...booking, age: e.target.value })} required />
            <button type="submit" className="primary">Book Seat</button>
          </form>

          <h2>Cancel a Seat</h2>
          <form className="stack-form" onSubmit={handleCancel}>
            <input placeholder="Bus ID" value={cancel.bus_id} onChange={(e) => setCancel({ ...cancel, bus_id: e.target.value })} required />
            <input placeholder="Seat No" type="number" value={cancel.seat_no} onChange={(e) => setCancel({ ...cancel, seat_no: e.target.value })} required />
            <button type="submit" className="danger">Cancel Seat</button>
          </form>

          <button className="undo-btn" onClick={handleUndo}>Undo Last Action</button>

          <h2>Passengers</h2>
          <div className="passenger-list">
            {passengers.length === 0 && <p className="muted">No passengers yet.</p>}
            {passengers.map((p, i) => (
              <div className="passenger-row" key={i}>
                <span>{p.name}</span>
                <span className="muted">Age {p.age}</span>
                <span>Bus {p.bus_id}</span>
                <span>Seat {p.seat_no}</span>
              </div>
            ))}
          </div>
        </section>
      </main>
    </div>
  );
}
