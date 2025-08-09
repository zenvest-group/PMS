import hmac
import hashlib
import time
import logging
from typing import Dict, Any, List
import requests

from ..config import settings
from ..rate_limiter import allow_request
from .base import OTAPlugin

logger = logging.getLogger(__name__)


class BookingPlugin(OTAPlugin):
    name = "booking"

    def _headers(self, payload: str = "") -> Dict[str, str]:
        timestamp = str(int(time.time()))
        message = f"{timestamp}.{payload}".encode("utf-8")
        secret = settings.booking_api_secret.encode("utf-8")
        signature = hmac.new(secret, message, hashlib.sha256).hexdigest()
        return {
            "X-API-KEY": settings.booking_api_key,
            "X-SIGNATURE": signature,
            "X-TIMESTAMP": timestamp,
            "Content-Type": "application/json",
        }

    def get_bookings(self) -> List[Dict[str, Any]]:
        if not allow_request("booking:get_bookings", settings.booking_rps_limit):
            time.sleep(0.2)
        url = f"{settings.booking_base_url}/v1/bookings"
        try:
            response = requests.get(url, headers=self._headers(), timeout=15)
            response.raise_for_status()
            data = response.json()
            if isinstance(data, dict) and "bookings" in data:
                return data["bookings"]
            if isinstance(data, list):
                return data
            return []
        except Exception as exc:
            logger.error("Booking get_bookings failed: %s", exc)
            return []

    def update_rates(self, room_id: str, price: float, currency: str = "EUR") -> Dict[str, Any]:
        if not allow_request("booking:update_rates", settings.booking_rps_limit):
            time.sleep(0.2)
        url = f"{settings.booking_base_url}/v1/rates"
        payload = {
            "room_id": room_id,
            "price": price,
            "currency": currency,
        }
        try:
            response = requests.post(url, json=payload, headers=self._headers(payload=str(payload)), timeout=15)
            response.raise_for_status()
            return response.json()
        except Exception as exc:
            logger.error("Booking update_rates failed: %s", exc)
            return {"status": "error", "message": str(exc)}