from abc import ABC, abstractmethod
from typing import List, Dict, Any


class OTAPlugin(ABC):
    name: str

    @abstractmethod
    def get_bookings(self) -> List[Dict[str, Any]]:
        raise NotImplementedError

    @abstractmethod
    def update_rates(self, room_id: str, price: float, currency: str = "EUR") -> Dict[str, Any]:
        raise NotImplementedError