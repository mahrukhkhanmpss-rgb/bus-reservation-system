"""
Bus Reservation System - FastAPI Backend
Reuses the same DSA data structures & algorithms as the CLI version:
Array, Linked List, Stack, Queue, Bubble Sort, Quick Sort,
Linear Search, Binary Search.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List

# =====================================================
#                DATA STRUCTURES
# =====================================================


class Node:
    def __init__(self, data):
        self.data = data
        self.next = None


class LinkedList:
    """Singly linked list used to store Bus and Passenger records."""

    def __init__(self):
        self.head = None
        self.count = 0

    def insert(self, data):
        node = Node(data)
        if not self.head:
            self.head = node
        else:
            curr = self.head
            while curr.next:
                curr = curr.next
            curr.next = node
        self.count += 1

    def delete(self, predicate):
        curr = self.head
        prev = None
        while curr:
            if predicate(curr.data):
                if prev:
                    prev.next = curr.next
                else:
                    self.head = curr.next
                self.count -= 1
                return curr.data
            prev = curr
            curr = curr.next
        return None

    def to_list(self):
        result = []
        curr = self.head
        while curr:
            result.append(curr.data)
            curr = curr.next
        return result


class Stack:
    """LIFO stack used for booking/cancellation history (Undo)."""

    def __init__(self):
        self.items = []

    def push(self, item):
        self.items.append(item)

    def pop(self):
        return self.items.pop() if not self.is_empty() else None

    def is_empty(self):
        return len(self.items) == 0


class Queue:
    """FIFO queue used for each bus's seat waiting list."""

    def __init__(self):
        self.items = []

    def enqueue(self, item):
        self.items.append(item)

    def dequeue(self):
        return self.items.pop(0) if not self.is_empty() else None

    def is_empty(self):
        return len(self.items) == 0

    def to_list(self):
        return list(self.items)


# =====================================================
#                     MODELS
# =====================================================


class Bus:
    def __init__(self, bus_id, name, source, destination, departure, total_seats, fare):
        self.bus_id = bus_id
        self.name = name
        self.source = source
        self.destination = destination
        self.departure = departure
        self.total_seats = total_seats
        self.seats = [False] * total_seats  # Array structure
        self.fare = fare
        self.waiting_queue = Queue()

    def available_seats(self):
        return self.seats.count(False)

    def to_dict(self):
        return {
            "bus_id": self.bus_id,
            "name": self.name,
            "source": self.source,
            "destination": self.destination,
            "departure": self.departure,
            "total_seats": self.total_seats,
            "fare": self.fare,
            "available_seats": self.available_seats(),
            "seats": self.seats,
            "waiting_count": len(self.waiting_queue.to_list()),
        }


class Passenger:
    def __init__(self, name, age, bus_id, seat_no):
        self.name = name
        self.age = age
        self.bus_id = bus_id
        self.seat_no = seat_no

    def to_dict(self):
        return {
            "name": self.name,
            "age": self.age,
            "bus_id": self.bus_id,
            "seat_no": self.seat_no,
        }


# =====================================================
#             SORTING & SEARCHING ALGORITHMS
# =====================================================


def bubble_sort_buses_by_fare(bus_list):
    arr = bus_list[:]
    n = len(arr)
    for i in range(n - 1):
        for j in range(n - 1 - i):
            if arr[j].fare > arr[j + 1].fare:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
    return arr


def quick_sort_buses_by_departure(bus_list):
    if len(bus_list) <= 1:
        return bus_list
    pivot = bus_list[len(bus_list) // 2]
    left = [b for b in bus_list if b.departure < pivot.departure]
    mid = [b for b in bus_list if b.departure == pivot.departure]
    right = [b for b in bus_list if b.departure > pivot.departure]
    return quick_sort_buses_by_departure(left) + mid + quick_sort_buses_by_departure(right)


def binary_search_bus_by_id(sorted_bus_list, bus_id):
    low, high = 0, len(sorted_bus_list) - 1
    while low <= high:
        mid = (low + high) // 2
        if sorted_bus_list[mid].bus_id == bus_id:
            return sorted_bus_list[mid]
        elif sorted_bus_list[mid].bus_id < bus_id:
            low = mid + 1
        else:
            high = mid - 1
    return None


def linear_search_buses_by_route(bus_list, source, destination):
    return [
        b
        for b in bus_list
        if b.source.lower() == source.lower() and b.destination.lower() == destination.lower()
    ]


# =====================================================
#               RESERVATION SYSTEM (CORE)
# =====================================================


class BusReservationSystem:
    def __init__(self):
        self.buses = LinkedList()
        self.passengers = LinkedList()
        self.history = Stack()

    def add_bus(self, bus):
        self.buses.insert(bus)

    def get_all_buses(self):
        return self.buses.to_list()

    def find_bus(self, bus_id):
        for bus in self.get_all_buses():
            if bus.bus_id == bus_id:
                return bus
        return None

    def search_by_route(self, source, destination):
        return linear_search_buses_by_route(self.get_all_buses(), source, destination)

    def search_by_id_fast(self, bus_id):
        buses_sorted = sorted(self.get_all_buses(), key=lambda b: b.bus_id)
        return binary_search_bus_by_id(buses_sorted, bus_id)

    def buses_sorted_by_fare(self):
        return bubble_sort_buses_by_fare(self.get_all_buses())

    def buses_sorted_by_departure(self):
        return quick_sort_buses_by_departure(self.get_all_buses())

    def book_seat(self, bus_id, passenger_name, age):
        bus = self.find_bus(bus_id)
        if not bus:
            return {"ok": False, "message": "Bus not found."}

        if bus.available_seats() == 0:
            bus.waiting_queue.enqueue((passenger_name, age))
            return {
                "ok": True,
                "waitlisted": True,
                "message": f"Bus full. {passenger_name} added to waiting list "
                f"(position {len(bus.waiting_queue.to_list())}).",
            }

        for i in range(bus.total_seats):
            if not bus.seats[i]:
                bus.seats[i] = True
                seat_no = i + 1
                passenger = Passenger(passenger_name, age, bus_id, seat_no)
                self.passengers.insert(passenger)
                self.history.push(("BOOK", bus_id, seat_no, passenger_name))
                return {
                    "ok": True,
                    "waitlisted": False,
                    "seat_no": seat_no,
                    "message": f"Seat {seat_no} booked for {passenger_name} on Bus {bus_id}.",
                }
        return {"ok": False, "message": "Booking failed."}

    def cancel_seat(self, bus_id, seat_no):
        bus = self.find_bus(bus_id)
        if not bus:
            return {"ok": False, "message": "Bus not found."}
        if seat_no < 1 or seat_no > bus.total_seats or not bus.seats[seat_no - 1]:
            return {"ok": False, "message": "Seat is not booked or invalid."}

        bus.seats[seat_no - 1] = False
        removed = self.passengers.delete(
            lambda p: p.bus_id == bus_id and p.seat_no == seat_no
        )
        self.history.push(("CANCEL", bus_id, seat_no, removed.name if removed else None))

        if not bus.waiting_queue.is_empty():
            name, age = bus.waiting_queue.dequeue()
            bus.seats[seat_no - 1] = True
            passenger = Passenger(name, age, bus_id, seat_no)
            self.passengers.insert(passenger)
            return {
                "ok": True,
                "message": f"Seat {seat_no} cancelled and reassigned to waitlisted passenger {name}.",
            }

        return {"ok": True, "message": f"Seat {seat_no} cancelled on Bus {bus_id}."}

    def undo_last_action(self):
        last = self.history.pop()
        if not last:
            return {"ok": False, "message": "No action to undo."}
        action, bus_id, seat_no, name = last
        bus = self.find_bus(bus_id)
        if action == "BOOK":
            bus.seats[seat_no - 1] = False
            self.passengers.delete(lambda p: p.bus_id == bus_id and p.seat_no == seat_no)
            return {"ok": True, "message": f"Undo: booking for {name} on seat {seat_no} reversed."}
        elif action == "CANCEL":
            return {
                "ok": True,
                "message": f"Undo: cancellation noted (manual re-booking required for {name}).",
            }

    def view_passengers(self, bus_id=None):
        all_p = self.passengers.to_list()
        if bus_id:
            return [p for p in all_p if p.bus_id == bus_id]
        return all_p


# =====================================================
#                    FASTAPI APP
# =====================================================

app = FastAPI(title="Bus Reservation System API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # dev only - restrict in production
    allow_methods=["*"],
    allow_headers=["*"],
)

system = BusReservationSystem()

# Preload sample data
system.add_bus(Bus(101, "Faisal Movers", "Karachi", "Lahore", "08:00", 5, 3500))
system.add_bus(Bus(102, "Daewoo Express", "Karachi", "Islamabad", "10:30", 4, 5000))
system.add_bus(Bus(103, "Skyways", "Lahore", "Multan", "07:15", 6, 1500))


# ---------------- Request bodies ----------------


class BusIn(BaseModel):
    bus_id: int
    name: str
    source: str
    destination: str
    departure: str
    total_seats: int
    fare: float


class BookIn(BaseModel):
    bus_id: int
    name: str
    age: int


class CancelIn(BaseModel):
    bus_id: int
    seat_no: int


# ---------------- Routes ----------------


@app.get("/api/buses")
def get_all_buses():
    return [b.to_dict() for b in system.get_all_buses()]


@app.post("/api/buses")
def add_bus(bus: BusIn):
    if system.find_bus(bus.bus_id):
        raise HTTPException(400, "A bus with this ID already exists.")
    system.add_bus(
        Bus(bus.bus_id, bus.name, bus.source, bus.destination, bus.departure, bus.total_seats, bus.fare)
    )
    return {"ok": True, "message": "Bus added successfully."}


@app.get("/api/buses/search")
def search_by_route(source: str, destination: str):
    results = system.search_by_route(source, destination)
    return [b.to_dict() for b in results]


@app.get("/api/buses/{bus_id}")
def search_by_id(bus_id: int):
    bus = system.search_by_id_fast(bus_id)
    if not bus:
        raise HTTPException(404, "Bus not found.")
    return bus.to_dict()


@app.get("/api/buses-sorted/fare")
def buses_sorted_by_fare():
    return [b.to_dict() for b in system.buses_sorted_by_fare()]


@app.get("/api/buses-sorted/departure")
def buses_sorted_by_departure():
    return [b.to_dict() for b in system.buses_sorted_by_departure()]


@app.post("/api/book")
def book_seat(payload: BookIn):
    return system.book_seat(payload.bus_id, payload.name, payload.age)


@app.post("/api/cancel")
def cancel_seat(payload: CancelIn):
    return system.cancel_seat(payload.bus_id, payload.seat_no)


@app.post("/api/undo")
def undo_last_action():
    return system.undo_last_action()


@app.get("/api/passengers")
def view_passengers(bus_id: Optional[int] = None):
    return [p.to_dict() for p in system.view_passengers(bus_id)]


@app.get("/")
def root():
    return {"message": "Bus Reservation System API is running. See /docs for API docs."}
