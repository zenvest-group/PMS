# Channel Manager MVP

Stack: FastAPI + PostgreSQL + Redis + React (DaisyUI) + Docker.

Run (Docker Swarm/Compose):

- Copy `.env.example` to `.env` and set secrets
- docker compose build
- docker compose up -d

Backend API:
- GET /bookings
- POST /sync
- POST /rates (upsert local rate)
- GET /rates/{room_id}
- POST /rates/apply (apply base_price × coefficient to Booking)

PWA: open http://localhost/ 
