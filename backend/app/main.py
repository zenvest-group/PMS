import logging
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List

from .config import settings
from .db import engine, get_db
from .models import Base, Booking, Rate
from .schemas import BookingOut, SyncResponse, UpdateRatesRequest, UpdateRatesResponse, RateIn, RateOut
from .logging_utils import configure_logging
from .ota.booking import BookingPlugin
from .ota.airbnb import AirbnbPlugin

configure_logging()
logger = logging.getLogger(__name__)

root_app = FastAPI(title="Channel Manager", version="1.0.0")
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@root_app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)


@root_app.get("/")
def root_health():
    return {"status": "ok"}


@app.get("/bookings", response_model=List[BookingOut])
def list_bookings(db: Session = Depends(get_db)):
    items = db.query(Booking).order_by(Booking.created_at.desc()).limit(500).all()
    return items


@app.post("/rates", response_model=RateOut)
def upsert_rate(rate_in: RateIn, db: Session = Depends(get_db)):
    rate = db.query(Rate).filter(Rate.room_id == rate_in.room_id).one_or_none()
    if rate is None:
        rate = Rate(
            room_id=rate_in.room_id,
            base_price=rate_in.base_price,
            season_coefficient=rate_in.season_coefficient,
            currency=rate_in.currency,
        )
        db.add(rate)
    else:
        rate.base_price = rate_in.base_price
        rate.season_coefficient = rate_in.season_coefficient
        rate.currency = rate_in.currency
    db.commit()
    db.refresh(rate)
    return rate


@app.get("/rates/{room_id}", response_model=RateOut)
def get_rate(room_id: str, db: Session = Depends(get_db)):
    rate = db.query(Rate).filter(Rate.room_id == room_id).one_or_none()
    if rate is None:
        raise HTTPException(status_code=404, detail="Rate not found")
    return rate


@app.post("/sync", response_model=SyncResponse)
def sync_all(db: Session = Depends(get_db)):
    providers = [BookingPlugin(), AirbnbPlugin()]
    total_imported = 0
    synced = []

    for provider in providers:
        try:
            bookings = provider.get_bookings()
            synced.append(provider.name)
            # Upsert bookings and prevent double-booking by unique constraint and overlap check
            for b in bookings:
                ota_res_id = str(b.get("id") or b.get("reservation_id"))
                check_in = b.get("check_in")
                check_out = b.get("check_out")
                room_id = str(b.get("room_id", "unknown"))
                existing = db.query(Booking).filter(
                    Booking.ota == provider.name,
                    Booking.ota_reservation_id == ota_res_id,
                ).one_or_none()
                if existing is None:
                    # Overlap protection: for the same room, ensure no existing booking overlaps [check_in, check_out)
                    overlap = db.query(Booking).filter(
                        Booking.room_id == room_id,
                        Booking.check_in < check_out,
                        Booking.check_out > check_in,
                    ).first()
                    if overlap:
                        logger.error("Overlap detected for room %s between %s-%s; existing %s-%s", room_id, check_in, check_out, overlap.check_in, overlap.check_out)
                        continue
                    item = Booking(
                        ota=provider.name,
                        ota_reservation_id=ota_res_id,
                        guest_name=b.get("guest_name", "Unknown"),
                        check_in=check_in,
                        check_out=check_out,
                        room_id=room_id,
                        total_price=float(b.get("total_price", 0)),
                        currency=b.get("currency", "EUR"),
                        status=b.get("status", "confirmed"),
                    )
                    db.add(item)
                    total_imported += 1
            db.commit()
        except Exception as exc:
            logger.error("Sync failed for %s: %s", provider.name, exc)
            db.rollback()

    return SyncResponse(status="ok", synced_providers=synced, bookings_imported=total_imported)


@app.post("/rates/apply", response_model=UpdateRatesResponse)
def apply_rates(req: UpdateRatesRequest):
    price = req.base_price * req.season_coefficient
    provider = BookingPlugin()
    resp = provider.update_rates(room_id=req.room_id, price=price, currency=req.currency)
    if resp.get("status") == "error":
        raise HTTPException(status_code=502, detail=resp.get("message", "Booking API error"))
    return UpdateRatesResponse(status="ok", provider=provider.name, applied_price=price, message=resp.get("message"))


# mount under /api
root_app.mount("/api", app)