from datetime import date, datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class BookingOut(BaseModel):
    id: int
    ota: str
    ota_reservation_id: str
    guest_name: str
    check_in: date
    check_out: date
    room_id: str
    total_price: float
    currency: str
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class RateIn(BaseModel):
    room_id: str
    base_price: float
    season_coefficient: float = Field(default=1.0)
    currency: str = Field(default="EUR")


class RateOut(RateIn):
    id: int
    updated_at: datetime

    class Config:
        from_attributes = True


class SyncResponse(BaseModel):
    status: str
    synced_providers: List[str]
    bookings_imported: int


class UpdateRatesRequest(BaseModel):
    room_id: str
    base_price: float
    season_coefficient: float = 1.0
    currency: str = "EUR"


class UpdateRatesResponse(BaseModel):
    status: str
    provider: str
    applied_price: float
    message: Optional[str] = None