from datetime import datetime, date
from sqlalchemy.orm import declarative_base
from sqlalchemy import Column, Integer, String, DateTime, Date, Float, UniqueConstraint, Index

Base = declarative_base()


class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    ota = Column(String(50), index=True)  # e.g., booking, airbnb
    ota_reservation_id = Column(String(100), nullable=False)
    guest_name = Column(String(255), nullable=False)
    check_in = Column(Date, nullable=False)
    check_out = Column(Date, nullable=False)
    room_id = Column(String(100), nullable=False)
    total_price = Column(Float, nullable=False)
    currency = Column(String(10), nullable=False, default="EUR")
    status = Column(String(50), nullable=False, default="confirmed")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    __table_args__ = (
        UniqueConstraint("ota", "ota_reservation_id", name="uq_ota_reservation"),
        Index("ix_booking_room_dates", "room_id", "check_in", "check_out"),
    )


class Rate(Base):
    __tablename__ = "rates"

    id = Column(Integer, primary_key=True)
    room_id = Column(String(100), index=True, nullable=False)
    base_price = Column(Float, nullable=False)
    season_coefficient = Column(Float, nullable=False, default=1.0)
    currency = Column(String(10), nullable=False, default="EUR")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    __table_args__ = (
        UniqueConstraint("room_id", name="uq_rate_room"),
    )