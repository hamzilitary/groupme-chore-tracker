from datetime import datetime, timedelta
from zoneinfo import ZoneInfo


def get_current_week_start(
    now: datetime | None = None
) -> datetime:

    timezone = ZoneInfo("America/Chicago")

    if now is None:
        now = datetime.now(timezone)
    else:
        now = now.astimezone(timezone)

    monday = now - timedelta(days=now.weekday())

    return monday.replace(
        hour=0,
        minute=0,
        second=0,
        microsecond=0
    )