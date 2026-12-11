# Bus Reservation System — Full Stack (FastAPI + React)

Same DSA logic as the CLI version (Array, Linked List, Stack, Queue, Bubble Sort,
Quick Sort, Linear Search, Binary Search) exposed through a REST API and a
React UI.

## Project Structure

```
backend/
  main.py            # FastAPI app + DSA data structures & algorithms
  requirements.txt
frontend/
  src/
    App.jsx           # Main React component
    index.css          # Styling
    main.jsx
  index.html
  package.json
  vite.config.js
```

## 1. Run the Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

- API base URL: http://localhost:8000/api
- Interactive API docs (auto-generated): http://localhost:8000/docs

## 2. Run the Frontend

In a separate terminal:

```bash
cd frontend
npm install
npm run dev
```

- Open http://localhost:5173
- The Vite dev server proxies `/api/*` requests to the backend on port 8000
  (see `vite.config.js`), so make sure the backend is running first.

## API Endpoints

| Method | Endpoint                      | Purpose                                  |
|--------|--------------------------------|-------------------------------------------|
| GET    | /api/buses                    | List all buses (Linked List traversal)    |
| POST   | /api/buses                    | Add a new bus                             |
| GET    | /api/buses/search?source=&destination= | Linear search by route          |
| GET    | /api/buses/{bus_id}           | Binary search by Bus ID                   |
| GET    | /api/buses-sorted/fare        | Bubble Sort by fare                       |
| GET    | /api/buses-sorted/departure   | Quick Sort by departure time              |
| POST   | /api/book                     | Book a seat (or join waiting queue)       |
| POST   | /api/cancel                   | Cancel a seat (auto-promotes waitlist)    |
| POST   | /api/undo                     | Undo the last booking (Stack pop)         |
| GET    | /api/passengers?bus_id=       | List passengers, optionally by bus        |

## Notes

- Data is stored in memory (resets when the backend restarts) — matches the
  original CLI project's scope. Swap in a database later if you need
  persistence.
- To build a production frontend bundle: `npm run build` inside `frontend/`
  (outputs to `frontend/dist/`).
