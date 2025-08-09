import logging
import requests
from .config import settings


class TelegramHandler(logging.Handler):
    def emit(self, record: logging.LogRecord) -> None:
        if not settings.telegram_bot_token or not settings.telegram_chat_id:
            return
        log_entry = self.format(record)
        try:
            requests.post(
                f"https://api.telegram.org/bot{settings.telegram_bot_token}/sendMessage",
                json={"chat_id": settings.telegram_chat_id, "text": f"[CM] {log_entry}"},
                timeout=5,
            )
        except Exception:
            # Avoid recursive logging
            pass


def configure_logging() -> None:
    root = logging.getLogger()
    if any(isinstance(h, TelegramHandler) for h in root.handlers):
        return
    root.setLevel(logging.INFO)

    formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s")

    console = logging.StreamHandler()
    console.setFormatter(formatter)
    root.addHandler(console)

    tg = TelegramHandler()
    tg.setLevel(logging.ERROR)
    tg.setFormatter(formatter)
    root.addHandler(tg)