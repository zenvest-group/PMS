from typing import Dict, Any, List

from .base import OTAPlugin


class AirbnbPlugin(OTAPlugin):
    name = "airbnb"

    def get_bookings(self) -> List[Dict[str, Any]]:
        return []

    def update_rates(self, room_id: str, price: float, currency: str = "EUR") -> Dict[str, Any]:
        return {"status": "ok", "message": "stub"}